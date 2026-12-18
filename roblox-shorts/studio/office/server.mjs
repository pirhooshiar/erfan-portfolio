// Agent office relay: zero-dependency WebSocket + HTTP server (Node 18+).
//   node roblox-shorts/studio/office/server.mjs        (PORT=8080 by default)
// The office page connects to ws://localhost:8080. Pipelines can either open a WebSocket and send
// JSON, or POST it:
//   curl -X POST localhost:8080/event -d '{"agent":"writer","state":"working","message":"Drafting ep07"}'
//   curl -X POST localhost:8080/event -d '{"type":"handoff","from":"writer","to":"art"}'
// Every valid message is broadcast to all other connected clients. Single-frame text messages only.
import http from "node:http";
import crypto from "node:crypto";

const PORT = Number(process.env.PORT) || 8080;
const clients = new Set();
const cors = { "access-control-allow-origin": "*", "access-control-allow-headers": "content-type" };

function frame(data, op = 1) {
  const len = data.length;
  const head = len < 126 ? Buffer.from([0x80 | op, len])
    : len < 65536 ? Buffer.from([0x80 | op, 126, len >> 8, len & 255])
    : Buffer.concat([Buffer.from([0x80 | op, 127]), (() => { const b = Buffer.alloc(8); b.writeBigUInt64BE(BigInt(len)); return b; })()]);
  return Buffer.concat([head, data]);
}

function parse(b) {
  if (b.length < 2) return null;
  const op = b[0] & 15, masked = b[1] & 128;
  let len = b[1] & 127, off = 2;
  if (len === 126) { if (b.length < 4) return null; len = b.readUInt16BE(2); off = 4; }
  else if (len === 127) { if (b.length < 10) return null; len = Number(b.readBigUInt64BE(2)); off = 10; }
  const maskAt = off;
  if (masked) off += 4;
  if (b.length < off + len) return null;
  const data = Buffer.from(b.subarray(off, off + len));
  if (masked) for (let i = 0; i < len; i++) data[i] ^= b[maskAt + (i & 3)];
  return { op, data, used: off + len };
}

function broadcast(text, except) {
  const f = frame(Buffer.from(text));
  for (const c of clients) if (c !== except && !c.destroyed) c.write(f);
  console.log(`→ ${clients.size - (except ? 1 : 0)} client(s): ${text}`);
}

const valid = (text) => { try { const m = JSON.parse(text); return m && typeof m === "object"; } catch { return false; } };

const server = http.createServer((req, res) => {
  if (req.method === "OPTIONS") { res.writeHead(204, cors).end(); return; }
  if (req.method === "POST" && req.url === "/event") {
    let body = "";
    req.on("data", (d) => { body += d; if (body.length > 1e6) req.destroy(); });
    req.on("end", () => {
      if (!valid(body)) { res.writeHead(400, cors).end("bad json\n"); return; }
      broadcast(body);
      res.writeHead(204, cors).end();
    });
    return;
  }
  res.writeHead(200, { "content-type": "text/plain", ...cors })
    .end(`agent office relay\nWebSocket: ws://localhost:${PORT}\nPOST /event with JSON\nclients: ${clients.size}\n`);
});

server.on("upgrade", (req, sock) => {
  const key = req.headers["sec-websocket-key"];
  if (!key) { sock.destroy(); return; }
  const accept = crypto.createHash("sha1").update(key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").digest("base64");
  sock.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${accept}\r\n\r\n`);
  clients.add(sock);
  let buf = Buffer.alloc(0);
  sock.on("data", (d) => {
    buf = Buffer.concat([buf, d]);
    let f;
    while ((f = parse(buf))) {
      buf = buf.subarray(f.used);
      if (f.op === 8) { sock.end(frame(Buffer.alloc(0), 8)); clients.delete(sock); return; }
      if (f.op === 9) { sock.write(frame(f.data, 10)); continue; }
      if (f.op === 1) { const t = f.data.toString(); if (valid(t)) broadcast(t, sock); }
    }
  });
  const drop = () => clients.delete(sock);
  sock.on("close", drop);
  sock.on("error", drop);
});

server.listen(PORT, () => console.log(`agent office relay on ws://localhost:${PORT} (POST /event too)`));
