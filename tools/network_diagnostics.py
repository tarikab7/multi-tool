import os
import requests
import asyncio
import subprocess
from tools.utils import yield_log, yield_error, yield_progress, yield_success

def query_doh_record(domain, record_type):
    url = "https://cloudflare-dns.com/dns-query"
    headers = {"accept": "application/dns-json"}
    params = {"name": domain, "type": record_type}
    try:
        response = requests.get(url, params=params, headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            answers = data.get("Answer", [])
            results = []
            for ans in answers:
                results.append(f"{ans.get('name')} ➔ {ans.get('data')} (TTL: {ans.get('TTL')})")
            return results
    except Exception:
        pass
    return []

def query_geoip(host):
    
    url = "https://ipapi.co/json/"
    if host:
        url = f"https://ipapi.co/{host}/json/"
    try:
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=5)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        return {"error": str(e)}
    return {}

async def run_ping(host):
    
    
    cmd = ['ping', '-c', '4', '-w', '5', host]
    
    process = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    stdout, stderr = await process.communicate()
    
    if process.returncode == 0:
        return True, stdout.decode('utf-8', errors='ignore')
    else:
        err = stderr.decode('utf-8', errors='ignore')
        out = stdout.decode('utf-8', errors='ignore')
        return False, out if out else err

async def run(params: dict):
    host = params.get("host", "").strip()
    op_type = params.get("op_type", "ping") 

    
    if host:
        host = host.replace("http://", "").replace("https://", "").split("/")[0].split(":")[0]

    if op_type == "ping":
        if not host:
            yield yield_error("Host address is required for Ping test.")
            return
        yield yield_log(f"Pinging target host '{host}'...")
        success, output = await run_ping(host)
        
        
        for line in output.splitlines():
            if line.strip():
                yield yield_log(line)
                
        yield yield_progress(100.0)
        if success:
            yield yield_success("Ping response received successfully.")
        else:
            yield yield_error("Failed to receive response from host.")
            
    elif op_type == "dns":
        if not host:
            yield yield_error("Domain is required for DNS lookup.")
            return
        yield yield_log(f"Querying Cloudflare DNS-over-HTTPS (DoH) for '{host}'...")
        
        record_types = ["A", "AAAA", "MX", "TXT", "NS"]
        loop = asyncio.get_running_loop()
        
        for idx, rec_type in enumerate(record_types, 1):
            yield yield_log(f"Fetching {rec_type} records...")
            results = await loop.run_in_executor(None, query_doh_record, host, rec_type)
            if results:
                for res in results:
                    yield yield_log(f"  [DNS] {res}")
            else:
                yield yield_log(f"  [DNS] No active {rec_type} records found.")
                
            progress = (idx / len(record_types)) * 100
            yield yield_progress(progress)
            
        yield yield_success("DNS records retrieved successfully.")

    else:
        
        lookup_type = f"IP: {host}" if host else "Self (Your public IP)"
        yield yield_log(f"Retrieving geographical location details for {lookup_type}...")
        
        loop = asyncio.get_running_loop()
        data = await loop.run_in_executor(None, query_geoip, host)
        
        yield yield_progress(100.0)
        
        if "error" in data:
            yield yield_error(f"Geo-IP lookup failed: {data['error']}")
        elif "ip" in data:
            yield yield_log(f"IP Address:  {data.get('ip')}")
            yield yield_log(f"Country:     {data.get('country_name')} ({data.get('country_code')})")
            yield yield_log(f"Region/City: {data.get('region')} / {data.get('city')}")
            yield yield_log(f"Latitude:    {data.get('latitude')}")
            yield yield_log(f"Longitude:   {data.get('longitude')}")
            yield yield_log(f"ISP:         {data.get('org')}")
            yield yield_log(f"ASN:         {data.get('asn')}")
            yield yield_success("Geo-IP lookup completed.")
        else:
            yield yield_error("Failed to parse Geo-IP details from response.")
