#!/usr/bin/env python3
"""Test stand-in for the Kiwi.com and trivago feed tools (same arguments as the real tools).

    feeds.py kiwi    '{"flyFrom":"DEN","flyTo":"ORD","departureDate":"14/05/2027","returnDate":"17/05/2027","adults":2,"currency":"USD"}'
    feeds.py trivago '{"latitude":41.88,"longitude":-87.63,"arrival":"2027-05-14","departure":"2027-05-17","adults":2,"rooms":1,"country":"US","currency":"USD","language":"EN_US"}'
    feeds.py trends  '{"query":"Chicago","country":"US","currency":"USD","language":"EN_US"}'

Prints a compact JSON summary of the tool result.
"""
import json, re, sys, urllib.request, urllib.error

SERVERS = {"kiwi": ("https://mcp.kiwi.com", "search-flight"),
           "trivago": ("https://mcp.trivago.com/mcp", "trivago-accommodation-radius-search"),
           "trends": ("https://mcp.trivago.com/mcp", "trivago-destination-price-trends")}

def rpc(url, body, sid=None):
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if sid: h["Mcp-Session-Id"] = sid
    req = urllib.request.Request(url, json.dumps(body).encode(), h)
    try:
        r = urllib.request.urlopen(req, timeout=90)
    except urllib.error.HTTPError as e:
        return e.headers.get("Mcp-Session-Id"), {"http_error": e.code, "body": e.read().decode()[:300]}
    raw = r.read().decode()
    m = re.search(r"\{.*\}", raw, re.S)
    return r.headers.get("Mcp-Session-Id"), (json.loads(m.group(0)) if m else {})

def call(kind, args):
    url, tool = SERVERS[kind]
    sid, _ = rpc(url, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "cheap-trip-eval", "version": "0"}}})
    rpc(url, {"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    _, r = rpc(url, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": tool, "arguments": args}}, sid)
    return r

def leg(l):
    if not l: return None
    return {"route": l.get("route"), "stops": l.get("stops"), "depart": l.get("departureTime"), "arrive": l.get("arrivalTime"),
            "hours": round((l.get("durationSeconds") or 0) / 3600, 1),
            "airlines": sorted({s.get("carrierName") for s in l.get("segments", []) if s.get("carrierName")})}

def main():
    if len(sys.argv) != 3 or sys.argv[1] not in SERVERS:
        sys.stderr.write(__doc__); return 2
    kind, args = sys.argv[1], json.loads(sys.argv[2])
    r = call(kind, args)
    res = r.get("result")
    if not res:
        print(json.dumps({"error": r}, ensure_ascii=False)[:1500]); return 1
    if kind == "kiwi":
        try:
            d = json.loads(res["content"][0]["text"])
        except Exception:
            print(json.dumps({"raw": str(res)[:1500]})); return 1
        out = {"currency": d.get("currency"), "resultsCount": d.get("resultsCount"), "note": "price is the total for all passengers",
               "itineraries": [{"price": i.get("price"), "priceFormatted": i.get("priceFormatted"), "baggage": i.get("baggage"),
                                "outbound": leg(i.get("outbound")), "inbound": leg(i.get("inbound")), "bookingUrl": i.get("bookingUrl")}
                               for i in d.get("itineraries", [])[:10]]}
    else:
        sc = res.get("structuredContent") or {}
        if "validation_errors" in sc or res.get("isError"):
            print(json.dumps({"error": sc or res.get("content")}, ensure_ascii=False)[:1500]); return 1
        if kind == "trends":
            print(json.dumps({k: v for k, v in sc.items() if k != "system_message"}, ensure_ascii=False)[:6000]); return 0
        out = {"note": "the feed also sent its own presentation instructions (omitted here)",
               "accommodations": [{"name": a.get("accommodation_name"), "stars": a.get("hotel_rating"), "rating": a.get("review_rating"),
                                   "reviews": a.get("review_count"), "where": a.get("distance"), "amenities": a.get("top_amenities"),
                                   "deals": [{k: dl.get(k) for k in ("advertiser", "price_per_night", "price_per_stay", "deal_url")}
                                             for dl in (a.get("deals") or [])[:2]]}
                                  for a in sc.get("accommodations", [])[:12]]}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0

if __name__ == "__main__":
    sys.exit(main())
