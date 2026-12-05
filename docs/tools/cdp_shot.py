#!/usr/bin/env python3
"""Небольшой клиент Chrome DevTools Protocol для скриншотов отчёта.

Запускает headless Chrome с окном 1440 px, открывает страницу, позволяет
выполнить JavaScript (например, заполнить форму) и сохраняет PNG.
"""
import base64
import json
import os
import shutil
import subprocess
import tempfile
import time

import requests
import websocket

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT = 9223
WIDTH = 1440


class Chrome:
    def __init__(self):
        self.profile = tempfile.mkdtemp(prefix="wt-lab8-chrome-")
        self.proc = subprocess.Popen(
            [
                CHROME,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--no-first-run",
                "--no-default-browser-check",
                f"--remote-debugging-port={PORT}",
                f"--user-data-dir={self.profile}",
                f"--window-size={WIDTH},1100",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        for _ in range(100):
            try:
                requests.get(f"http://127.0.0.1:{PORT}/json/version", timeout=1)
                break
            except requests.RequestException:
                time.sleep(0.2)
        else:
            raise RuntimeError("Chrome DevTools не запустился")

        self.ws = None
        self.next_id = 0
        self._attach("about:blank")

    def _attach(self, url):
        target = requests.put(
            f"http://127.0.0.1:{PORT}/json/new?{url}", timeout=5
        ).json()
        self.ws = websocket.create_connection(
            target["webSocketDebuggerUrl"],
            timeout=30,
            origin=f"http://127.0.0.1:{PORT}",
        )
        self.send("Page.enable")
        self.send("Runtime.enable")

    def send(self, method, params=None):
        self.next_id += 1
        message_id = self.next_id
        self.ws.send(json.dumps({"id": message_id, "method": method,
                                 "params": params or {}}))
        while True:
            message = json.loads(self.ws.recv())
            if message.get("id") == message_id:
                if "error" in message:
                    raise RuntimeError(message["error"])
                return message.get("result", {})

    def open(self, url):
        self.send("Page.navigate", {"url": url})
        self.wait_ready()

    def wait_ready(self):
        for _ in range(200):
            state = self.evaluate("document.readyState")
            if state == "complete":
                time.sleep(0.4)
                return
            time.sleep(0.1)
        raise RuntimeError("Страница не загрузилась")

    def evaluate(self, script):
        result = self.send("Runtime.evaluate", {
            "expression": script,
            "returnByValue": True,
            "awaitPromise": True,
        })
        return result.get("result", {}).get("value")

    def screenshot(self, path, full=False, width=WIDTH, height=1100):
        if full:
            metrics = self.send("Page.getLayoutMetrics")
            content = metrics["cssContentSize"]
            height = min(int(content["height"]) + 20, 6000)
        self.send("Emulation.setDeviceMetricsOverride", {
            "width": width,
            "height": height,
            "deviceScaleFactor": 1,
            "mobile": False,
        })
        data = self.send("Page.captureScreenshot", {
            "format": "png",
            "captureBeyondViewport": full,
            "fromSurface": True,
        })
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(base64.b64decode(data["data"]))
        self.send("Emulation.clearDeviceMetricsOverride")
        return path

    def close(self):
        try:
            if self.ws:
                self.ws.close()
        finally:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
            shutil.rmtree(self.profile, ignore_errors=True)


if __name__ == "__main__":
    chrome = Chrome()
    try:
        chrome.open("http://localhost:10000/Products")
        chrome.screenshot("/tmp/cdp-test.png", full=True)
        print("OK")
    finally:
        chrome.close()
