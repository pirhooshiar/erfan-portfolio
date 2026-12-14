// Phone <-> console link.
// Default: PeerJS (WebRTC data channel, free public broker). No server of our own needed.
// ?local=1 on both pages: BroadcastChannel, for testing with two tabs in one browser.

const PREFIX = 'airsports-v1-';
const LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ';
const LOCAL = new URLSearchParams(location.search).has('local');

export function makeCode() {
  let s = '';
  for (let i = 0; i < 4; i++) s += LETTERS[Math.floor(Math.random() * LETTERS.length)];
  return s;
}
export const isLocal = LOCAL;

/* ---------------- console side ---------------- */
export class Host {
  constructor(h) {
    this.h = h;            // {onReady(code), onJoin(player), onLeave(player), onData(player,msg), onError(err)}
    this.players = [];     // {id, slot, conn, name, color}
    this.code = null;
    let saved = null;
    try { saved = localStorage.getItem('air.room'); } catch (e) {}
    this.open(saved || makeCode());
  }
  open(code) {
    this.code = code;
    try { localStorage.setItem('air.room', code); } catch (e) {}
    if (LOCAL) return this.openLocal(code);
    this.peer = new Peer(PREFIX + code, { debug: 1 });
    this.peer.on('open', () => this.h.onReady(code));
    this.peer.on('connection', conn => this.accept(conn));
    this.peer.on('disconnected', () => { try { this.peer.reconnect(); } catch (e) {} });
    this.peer.on('error', err => {
      if (err.type === 'unavailable-id') { this.peer.destroy(); this.open(makeCode()); }
      else this.h.onError && this.h.onError(err);
    });
  }
  openLocal(code) {
    this.bc = new BroadcastChannel('air-' + code);
    const conns = {};
    this.bc.onmessage = e => {
      const { from, to, msg } = e.data;
      if (to !== 'host') return;
      if (!conns[from]) {
        const conn = {
          peer: from, open: true, handlers: {},
          on(ev, fn) { this.handlers[ev] = fn; },
          send: m => this.bc.postMessage({ from: 'host', to: from, msg: m }),
          close() {}
        };
        conns[from] = conn;
        this.accept(conn);
        conn.handlers.open && conn.handlers.open();
      }
      if (msg && msg.t === 'bye') { conns[from].handlers.close && conns[from].handlers.close(); delete conns[from]; return; }
      conns[from].handlers.data && conns[from].handlers.data(msg);
    };
    setTimeout(() => this.h.onReady(code), 50);
  }
  accept(conn) {
    const join = () => {
      // reuse the slot of a phone that reconnects with the same id
      let p = this.players.find(x => x.id === conn.peer);
      if (p) { p.conn = conn; p.online = true; }
      else {
        const used = this.players.filter(x => x.online).map(x => x.slot);
        let slot = 0; while (used.includes(slot)) slot++;
        const old = this.players.find(x => x.slot === slot);
        if (old) this.players.splice(this.players.indexOf(old), 1);
        p = { id: conn.peer, slot, conn, online: true };
        this.players.push(p);
      }
      this.send(p, { t: 'welcome', slot: p.slot });
      this.h.onJoin(p);
    };
    conn.on('open', join);
    if (conn.open && LOCAL) {/* local opens via handler call */}
    conn.on('data', d => {
      const p = this.players.find(x => x.conn === conn);
      if (p) this.h.onData(p, d);
    });
    conn.on('close', () => {
      const p = this.players.find(x => x.conn === conn);
      if (p) { p.online = false; this.h.onLeave(p); }
    });
  }
  send(p, msg) { try { p.conn && p.online && p.conn.send(msg); } catch (e) {} }
  broadcast(msg) { this.players.forEach(p => this.send(p, msg)); }
  online() { return this.players.filter(p => p.online).sort((a, b) => a.slot - b.slot); }
}

/* ---------------- phone side ---------------- */
export class Client {
  constructor(code, h) {
    this.code = code; this.h = h; // {onOpen, onClose, onData, onStatus}
    let id = null;
    try { id = sessionStorage.getItem('air.pid'); } catch (e) {}
    if (!id) { id = 'p' + Math.random().toString(36).slice(2, 10); try { sessionStorage.setItem('air.pid', id); } catch (e) {} }
    this.id = id;
    this.open = false;
    LOCAL ? this.connectLocal() : this.connect();
  }
  connectLocal() {
    this.bc = new BroadcastChannel('air-' + this.code);
    this.bc.onmessage = e => { if (e.data.to === this.id) this.h.onData(e.data.msg); };
    this.open = true;
    this.send({ t: 'hello' });
    this.h.onOpen();
    addEventListener('pagehide', () => this.send({ t: 'bye' }));
  }
  connect() {
    this.h.onStatus('Connecting…');
    this.peer = new Peer(PREFIX + 'c-' + this.id, { debug: 1 });
    this.peer.on('open', () => this.dial());
    this.peer.on('error', err => {
      if (err.type === 'peer-unavailable') { this.h.onStatus('Console not found. Check the room code.'); this.retry(); }
      else if (err.type === 'unavailable-id') { this.peer.destroy(); this.id += 'x'; this.connect(); }
      else { this.h.onStatus('Network hiccup, retrying…'); this.retry(); }
    });
    this.peer.on('disconnected', () => { try { this.peer.reconnect(); } catch (e) {} });
  }
  dial() {
    const c = this.peer.connect(PREFIX + this.code, { reliable: true });
    this.conn = c;
    c.on('open', () => { this.open = true; this.send({ t: 'hello' }); this.h.onOpen(); });
    c.on('data', d => this.h.onData(d));
    c.on('close', () => { this.open = false; this.h.onClose(); this.retry(); });
  }
  retry() {
    clearTimeout(this.rt);
    this.rt = setTimeout(() => { if (!this.open && this.peer && !this.peer.destroyed) this.dial(); }, 1500);
  }
  send(msg) {
    if (!this.open) return;
    if (LOCAL) this.bc.postMessage({ from: this.id, to: 'host', msg });
    else try { this.conn.send(msg); } catch (e) {}
  }
}
