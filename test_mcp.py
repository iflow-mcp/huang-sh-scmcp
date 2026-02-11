#!/usr/bin/env python3
import asyncio
import json
import sys
import os

async def test_mcp():
    # Increase buffer size
    proc = await asyncio.create_subprocess_exec(
        sys.executable, "-m", "scmcp", "run",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        limit=10*1024*1024  # 10MB buffer
    )
    
    await asyncio.sleep(2)
    
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "clientInfo": {"name": "test", "version": "1.0"}
        }
    }
    
    proc.stdin.write((json.dumps(init_request) + "\n").encode())
    await proc.stdin.drain()
    
    # Read all until newline
    buffer = b""
    while True:
        char = await proc.stdout.read(1)
        if not char:
            break
        buffer += char
        if char == b"\n":
            line = buffer.decode().strip()
            buffer = b""
            if line.startswith('{'):
                print(f"Initialize OK")
                
                tools_request = {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/list",
                    "params": {}
                }
                proc.stdin.write((json.dumps(tools_request) + "\n").encode())
                await proc.stdin.drain()
                
                # Read tools response
                buffer = b""
                while True:
                    char = await proc.stdout.read(1)
                    if not char:
                        break
                    buffer += char
                    if char == b"\n":
                        line = buffer.decode().strip()
                        buffer = b""
                        if line.startswith('{'):
                            tools_response = json.loads(line)
                            if "result" in tools_response and "tools" in tools_response["result"]:
                                count = len(tools_response['result']['tools'])
                                print(f"Found {count} tools")
                                proc.terminate()
                                await proc.wait()
                                return True
                        break
                break
    
    proc.terminate()
    await proc.wait()
    return False

if __name__ == "__main__":
    result = asyncio.run(test_mcp())
    print(f"Test result: {result}")
