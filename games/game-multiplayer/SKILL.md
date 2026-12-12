---
name: game-multiplayer
description: Use when a game goes online or co-op in any engine: host and join, RPCs and remote calls, player authority, spawners and synchronizers, lobbies and login, a dedicated or headless server build, lag, rubber-banding, prediction or rollback, cheating, bandwidth, or platform backends (Steam, Nakama, WebRTC). Symptoms: players do not appear on the client, checksum failures, node-not-found on a remote call, desync, the server build is huge, a client never connects. Engine-agnostic: principles, numbers, and checks that transfer; adapt the implementation to your engine's API.
license: MIT
---

# Game Multiplayer (engine-agnostic)

Adapted from `scenario-godot-multiplayer` (Scenario Labs, MIT) — the
expert knowledge distilled out of its Godot-specific implementation. The
Godot original proves each claim live in Godot 4.7.2 with measured
numbers; this version keeps the numbers and the checks, and leaves the API
calls to your engine.

Expert level here means the networked game is proven with several
processes, under injected latency, before anyone plays it: authority is a
written decision per object, every client message is a request the server
checks, and replication cost is measured in KiB/s.

## Stance (the expert delta)

1. **Decide authority per object before writing code.** Someone must own
   each object's data. Client authority over the body is fine for casual
   co-op; competitive or cheat-prone games keep the body on the server
   and give clients their input only. Deciding condition: cost of
   cheating against cost of input lag. Measured at 250 ms RTT: server
   authority shows your own move after 294 to 310 ms, client authority
   after 11 to 22 ms, and a client-authority cheater's 50 m jump stuck.
2. **Set authority from the node name when the node enters the tree.**
   Name each player node with its peer id and set authority on entry, so
   it holds before initialization. Do not read a spawn-synced property
   there: on every client copy measured, the peer id was still 0 at
   entry.
3. **Every client-callable remote call is a request.** Read the sender id
   first (it is 0 after an await, measured), check that the sender owns
   the target and that the values are possible, then act. A forged
   teleport for another player and a 30 m jump were both rejected in the
   live test.
4. **The remote-call checksum compares method names only, whatever the
   docs say.** A name missing on one side logs a checksum failure on both
   sides and calls are matched by sorted index: the client called `b`
   and the server ran `a`. A different mode only fails per call ("not
   allowed"), a different argument count fails per call, different
   call-local or transfer mode passes silently. Keep server and client on
   one script per node path (one codebase).
5. **Test with latency and three players.** Localhost hides every latency
   bug; two players hide what a bystander sees. Add delay, jitter and
   loss on localhost without root (a UDP lag proxy).
6. **Replication cost is a design input.** Always-send transmits every
   network frame whether or not the value changed; on-change is reliable
   and costs more than always-send while values move (measured: 72.6
   against 100 KiB/s for 50 moving props). A headless server is uncapped:
   145 fps here, 2.2 to 2.4 times the bandwidth of 60 fps. Cap it or set
   a replication interval. Cut by visibility.
7. **Know which connection event fires where.** On a joining client, the
   peer-connected event fires once per existing peer, server included;
   the connected-to-server event fires on clients only, so send client
   info there, not from peer-connected. After the server leaves, the
   unique id reads 0: skip id 0 in registries and spawn loops.
8. **The server stops speed hacks, not wall hacks.** Server authority
   blocks impossible moves and infinite health; it does not stop wall
   hacks or aimbots, because every client still receives everyone's
   position. Interest management (synchronizer visibility, server
   line-of-sight checks) limits the leak.
9. **The dedicated server is the same project exported in dedicated-
   server mode.** That mode forces headless display and dummy audio even
   without a headless flag (measured on the exported binary), and
   stripping visuals removed a 3.1 MB texture from the server pack.

## Establish first

Genre and player count; who may cheat (competitive, co-op, friends only);
platforms (browser means WebSocket or WebRTC, no raw UDP); topology
(dedicated server, listen server, relay or P2P); a backend already chosen
(Steam, Nakama, Colyseus, own server); hosting budget (cloud costs money:
ask before any deployment); tick and target RTT (default 60 Hz server,
play tested at 100 and 250 ms). Defaults: one project, server authority
with input-only clients for anything competitive, UDP for desktop and
mobile, WebSocket behind TLS for the web.

## Workflow

1. **Network design note.** Per object: owner, what replicates
   (synchronizer property and mode), what is an event (remote call with
   mode, transfer and channel), what a client may request. Streams of
   unreliable ordered updates get their own transfer channel; idle
   players send nothing below a velocity threshold. GATE: no object
   without an owner; no client-owned health, score or inventory unless
   the brief accepts cheating.
2. **Build the replication in code.** Write scenes with the replication
   config set in code; the replication panel is for humans. Players:
   name = peer id, add with a readable name, authority on entry. GATE:
   audit has no flags (root paths resolve, no object or resource-id
   property, no generated node names, intervals match modes).
3. **Session test on localhost.** Run a server and 2 to 3 clients, each
   in its own project copy. Cover the lobby gate, a late joiner, a
   leaver, cheat remote calls, and a password through the auth callback
   on both sides. GATE: every client sees every player, the late joiner
   sees all, the leaver's node is freed everywhere, authority report
   correct, forged calls rejected, logs clean.
4. **Latency pass.** Rerun through a lag proxy at 100 and 250 ms, then
   250 ms with 30 ms jitter and 5% loss; measure how far behind the
   server truth a remote client shows a player. GATE: the numbers fit
   the genre, or prediction is planned (rollback netcode or own).
5. **Bandwidth pass.** Server KiB/s per client, per mode, interval and
   visibility. GATE: under the budget at max players, fps capped.
6. **Web and transports.** Same session over WebSocket; for a browser
   build, run the client in headless Chrome. WebSocket is TCP:
   "unreliable" calls arrive reliable and ordered, with head-of-line
   blocking under loss; WebRTC gives unreliable browser channels but
   needs signalling, STUN/TURN and a native extension on desktop. An
   HTTPS page needs secure WebSocket. A background tab stops the update
   loop and the socket drops: build reconnect. GATE: the browser client
   joins, sees all players, RTT measured.
7. **Dedicated server.** Export in dedicated-server mode, compare client
   and server packs, run the exported binary without a headless flag and
   connect clients. Flush stdout on print for systemd or journal logs.
   GATE: dedicated-server feature true, display headless, no client
   textures in the pack, exit 0.
8. **Look.** A windowed observer client captures the replicated world;
   open it. GATE: players where the server says, colors per peer,
   nothing missing.

## Prediction, rollback and backends (not run here)

Rollback netcode gives server authority with client prediction and
rollback: input gathered on the network tick, logic in a rollback tick,
a tick interpolator for display. Prove it on a small prototype first: it
is opinionated. Deterministic input-only rollback fits fighting and
RTS-like games with 2 to 8 players. Steam, Nakama, Colyseus and WebRTC
P2P swap the peer and lobby calls; authority, spawner and synchronizer
code stays the same. None of these ran in the original: they need a
third-party add-on, an account or a signalling server. Verify against
the installed release before quoting an API.

## Numbers

| Value | Measured (original's machine, localhost) | Relative to |
| --- | --- | --- |
| Remote-call round trip, no proxy | 16 to 19 ms | 60 fps both ends; one frame each way dominates |
| RTT statistic | 15 to 23 ms | same |
| Own input to visible motion, server authority | 47 to 52 ms | about 3 frames |
| Remote view behind server truth | 20 to 30 ms, 0.07 m error at 3 m/s | no proxy |
| Same at 100 / 250 ms RTT | 70 to 80 / 150 to 155 ms; 0.22 / 0.44 m | lag proxy, adds about 6 ms per direction |
| 50 props, always-send, 60 fps | 72.6 KiB/s, moving or idle | 1 client |
| On-change moving / idle | 98 to 101 / 2.3 KiB/s | same |
| Always-send, replication interval 0.05 | 21 to 22 KiB/s | same |
| Always-send, uncapped headless server (145 fps) | 160 to 175 KiB/s | same |
| Auth timeout default; kick of a silent peer | 3.0 s; 1.50 s after setting 1.5 | server |
| Web export, single-thread | 40 MB, wasm 39.5 MB (10.1 MB gzip) | handoff to performance |
| Dedicated server pack / client pack | 0.11 / 3.27 MB (3.1 MB texture stripped) | same project |
| Spawn limit | 0 = unlimited (default); limit 2: third spawn logs "spawn limit reached", returns null, clients get 2 | raise it to max players |

## Quality gates

- Measurable: audit flags empty; every role ok with no unexpected
  engine error; players seen equals the player count everywhere;
  authority correct; teleport counts as expected; RTT and replication
  delay at 100 and 250 ms; KiB/s per mode; remote-call audit reviewed;
  exported server boot correct.
- Visual: observer capture shows every player; under 250 ms no streak
  after a teleport; the browser screenshot shows the replicated players.

## Common mistakes

| Mistake | What it looks like | Fix |
| --- | --- | --- |
| Players spawned only on the server without a spawner, or spawner path empty | client sees nobody | spawner with a spawn path and the scene in its list; server adds the child |
| Authority read from a synced property on entry | authority 1 everywhere on clients | authority from the node name |
| Runtime node without a readable name | generated names, "node not found" on remote calls | readable names |
| Await before reading the sender id | sender 0, validation passes or fails wrongly | read the sender first |
| Remote call added on the server script only | checksum error, the wrong method runs | one script, or a pair check |
| Object or resource as a remote-call argument | no error; receiver gets an encoded object id | send ids, paths or plain data |
| Client owns its body in a competitive game | speed and teleport hacks stick | input-only authority plus server simulation |
| Headless server not capped | 2.4 times the bandwidth | cap fps or set intervals |
| Server relay turned off for a P2P-style feature | "attempt to call with unknown peer id" | keep relay on, or route through the server |
| Freeing a networked branch in the wrong order | "isn't currently active", "node not found" | peer offline, free contents, drop custom API, free branch |
| Server export in normal mode | full-size pack, window opens | dedicated server export mode, strip visuals |
| Server start inside an assert | works from the editor; the release export never listens | check the error return, then act (assert bodies are stripped in release) |
| Client info sent from peer-connected, or id 0 registered | duplicate nodes on late joiners, a phantom player | connected-to-server event; skip id 0 |
| Client and server on different engine versions | connection or protocol failures | same engine build (protocol changed across versions) |

## What this version drops (and why)

The Godot original's runnable layer is Godot-only and is intentionally
left out here: the `gd_net` Python toolkit, GDScript AgentKit code
(`net_build`, session harness, UDP lag proxy), `SceneMultiplayer` /
`MultiplayerSpawner` / `MultiplayerSynchronizer` / `@rpc` API calls,
ENet and WebSocket peer specifics, and headless `godot` test runs. What
remains is the part that transfers: the authority decision, the
request-validation rule, the latency and bandwidth numbers, and the
session-test discipline. If you later adopt a specific engine, re-attach
that engine's API to each check — the numbers don't change.
