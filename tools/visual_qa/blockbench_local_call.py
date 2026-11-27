"""Small localhost MCP client; no desktop focus or simulated input.

Use only tool schemas inspected from the running Blockbench server.
Responses are saved exclusively to a new caller-specified file.
"""
import argparse
import json
import urllib.request
from pathlib import Path


class Blockbench:
    def __init__(self):
        self.headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        self.counter = 0
        self.request("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "umr-reference-study", "version": "0.1"}})

    def request(self, method, params):
        self.counter += 1
        data = json.dumps({"jsonrpc": "2.0", "id": self.counter, "method": method, "params": params}).encode()
        request = urllib.request.Request("http://127.0.0.1:3000/bb-mcp", data=data, headers=self.headers)
        with urllib.request.urlopen(request, timeout=30) as response:
            if response.headers.get("Mcp-Session-Id"):
                self.headers["Mcp-Session-Id"] = response.headers["Mcp-Session-Id"]
            result = json.loads(response.read())
        if "error" in result:
            raise RuntimeError(result["error"])
        return result["result"]

    def call(self, name, arguments):
        result = self.request("tools/call", {"name": name, "arguments": arguments})
        if result.get("isError"):
            raise RuntimeError(result)
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("tool")
    parser.add_argument("arguments", help="JSON argument file")
    parser.add_argument("output", help="New response JSON file")
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists():
        raise FileExistsError(output)
    result = Blockbench().call(args.tool, json.loads(Path(args.arguments).read_text(encoding="utf-8")))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream)
    for content in result.get("content", []):
        if content["type"] == "text":
            print(content["text"][:5000])
        else:
            print(content["type"], "saved in", output)
