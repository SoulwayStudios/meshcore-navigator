> [!WARNING]
> **Early Development Notice**: MESHCORE NAVIGATOR is under active community development. Bug reports, diagnostic logs, and feature requests are very welcome!
> If you find MESHCORE NAVIGATOR useful, consider supporting development on [Buy Me a Coffee](https://buymeacoffee.com/soulwaystudios).

---

## 🌟 What's New in v0.11.4

### 🐛 Null SNR Startup & Channel-Load Crash Fix (Issue #17)
- **Safe Chat & Node Telemetry Rendering**: Guarded `MessageBubble` and `NodeInfoDialog` in `meshcore_tray/ui/chat_widget.py` against `None` or non-numeric `snr`/`rssi` metadata values so loading channels or starting the app with existing local message history containing null SNR values no longer crashes with `TypeError`.
- **Root-Cause MQTT & SQLite Telemetry Fix**: Stopped `MqttService` from persisting `{"snr": null, "rssi": null}` when broker payloads omit RF telemetry, and hardened `Storage.save_message` so missing telemetry preserves existing contact signal stats instead of storing `NULL`.
- **Cross-UI & Driver Telemetry Hardening**: Added a shared `safe_float` helper and hardened SNR/RSSI parsing and formatting across `RepeaterConsoleWidget`, `NavDock`, `DMsView`, `HeardFloodsView`, `MeshMapWidget`, `RoomServersView`, `PixooRenderer`, and `MeshCoreDriver`.

---

## 🌟 What's New in v0.11.3

### ✈️ ADS-B Tactical Alert Audio Path Parsing Hardening (Issues #13 & #15)
- **Windows File URI & URL-Encoding Support**: Expanded `normalize_sound_path` in `AlertAudioManager` to seamlessly parse `file:///` and `file://` URI schemes, mixed forward/backward slashes, surrounding quotes, and URL-encoded strings (`%20` for spaces) when dragging and dropping audio files or pasting paths.
- **Windows MCI Media Type Fallbacks**: Added explicit fallback type flags (`type mpegvideo` for MP3 and `type waveaudio` for WAV) in the Windows MCI playback pipeline, ensuring custom alert audio plays on Windows systems without registered shell file associations.

### 🐛 Map Crash Prevention & Compatibility (Issue #14)
- **Defensive Bridge Method Alias**: Added defensive `load_contacts` method on `MeshMapWidget` that forwards safely to `refresh_map_data()`, guaranteeing zero runtime `AttributeError` exceptions from any legacy scripts or bridge events.

---

## 🌟 What's New in v0.11.2

### ✈️ ADS-B Aircraft Overlay External Browser Delegation
- **System Default Web Browser Integration**: Aircraft tracking links (ADS-B Exchange, Flightradar24, FlightAware, and aircraft photo source credits) in both 2D and 3D map views now reliably open directly in the user's OS default external web browser via `QDesktopServices.openUrl` instead of navigating the internal map view.
- **WebEngine Map Hijack Prevention**: Overrode `acceptNavigationRequest` and `createWindow` in `LoggingWebEnginePage` to intercept external HTTP and HTTPS links, `target="_blank"`, and `window.open` requests across the map canvas, preventing external websites from taking over the map frame.
- **Document-Level Click Interception**: Added capture-phase click isolation in the map template (`window.openExternalAircraftUrl`) to prevent external link clicks from bubbling or causing in-app frame replacement.

---

## 🌟 What's New in v0.11.1

### ✈️ ADS-B Tactical Proximity Alert In-App Audio (Issues #13 & #15)
- **Direct Sound Card Audio Playback**: Dedicated in-app audio engine playing alert tones directly through the user's active sound card / speakers on both Windows and Linux, completely bypassing the PC motherboard buzzer.
- **Eliminated Windows Motherboard Beep**: Replaced tray notification warning icon with `NoIcon` to prevent the Windows shell from executing `MB_ICONWARNING` system timer beeps.
- **Custom Sound File Support**: Configure custom `.wav`, `.mp3`, `.ogg`, or `.flac` alert tones with robust Windows path normalization handling quotes, mixed slashes, and missing file fallbacks.
- **Synthesized Tactical Radar Chime**: Built-in multi-pulse radar warning chime (880Hz / 1320Hz / 1760Hz with exponential decay envelopes) generated entirely in Python without external audio dependencies.
- **Native OS Sound Server Dispatch**:
  - **Linux**: Direct zero-latency output via PipeWire (`pw-play`), PulseAudio (`paplay`), or ALSA (`aplay`), with `mpv`/`ffplay` fallback.
  - **Windows**: Native zero-latency `winsound.PlaySound` (for WAV) and Windows Media Control Interface (`mciSendString`) / `QMediaPlayer` (for MP3/OGG).
- **Settings & Map Controls**: Full audio configuration panel under **Settings -> Notifications -> ADS-B Tactical Proximity Alert Audio** with file browser and direct "▶ Test Alert Sound" button, plus live sound status indicator on the map's ADS-B overlay card.

### 🌊 Rogue Ocean Nodes & Corrupt Phantom Repeater Purging
- **Deep Ocean Coordinate Detection**: Integrated `is_ocean_coordinate()` in core models to identify and reject corrupted coordinates in deep ocean zones (Null Island / Gulf of Guinea, North Atlantic Ocean west of Europe/Iberia, and open waters of the Bay of Biscay).
- **Bit-Flipped & Shifted Duplicate Purging**: Startup database sanitization automatically detects and purges phantom duplicate nodes sharing the same alias with bit-flipped public keys or distant ocean coordinates (e.g. rogue Browney Repeater phantom).
- **Tightened Physical RF Radius**: Reduced maximum plausible mesh radius from 2000–2500km to a realistic 1200km across driver, map, and database checks.
- **MQTT Guarding**: Validates advert coordinate plausibility and prevents corrupted MQTT packets from resurrecting phantom nodes.

### 🐛 Stability & Crash Fixes
- **Mesh Map "Mark All Known" Crash**: Resolved `AttributeError: 'MeshMapWidget' object has no attribute 'load_contacts'` when marking discovered nodes as known from the map view.

---

## 🌟 What's New in v0.11.0

### 🚄 UK Rail Live Tracking Map Layer (Network Rail Integration)
- Live train positioning across the entire UK rail network patterned after `trainmap.co.uk`, tracking passenger and freight services in real-time.
- Directional SVG train markers oriented along track heading vectors with live punctuality color coding.
- Granular Infrastructure Layer Toggles: Tracks (🛤️), Active Routes (⚡), Passenger Stations (🚉), Signals (🚦), and Line Speeds.
- Proximity alert engine with system tray notification dispatch whenever a train approaches within 2km of the monitored home station.

---

## 🌟 What's New in v0.10.0

### 🌐 3D Terrain & Airspace Perspective
- **MapLibre GL 3D Globe & Elevation**: Seamless digital elevation model (DEM) terrain rendering using AWS Open Data Terrarium elevation tiles and OpenFreeMap Dark vector tiles (100% key-free out of the box).
- **Interactive Camera Pitch & Orbit**: Smooth 3D tilt, bearing rotation, and pitch controls (`Ctrl+Middle-drag` or middle-click) with instant preset toggles (`📐 58° Pitch` and `🧭 Top-down`).
- **Dark Themed 3D Controls**: Fully styled navigation controls (Zoom in, Zoom out, Pitch/Bearing compass) and attribution info button in sleek `#18191C` dark charcoal with crisp slate/white SVG icons and cyan links, perfectly matching the dark map aesthetic.
- **Custom Tile Style & API Key Manager**: Built-in modal dialog supporting custom vector tile styles (e.g. MapTiler, Mapbox, or self-hosted) and 2D CARTO dark basemap keys.

### 🗺️ Expandable Map & Mirrored Dual-Dock Layout
- **Full Window Map Mode (`Ctrl+M`)**: Dedicated maximize/restore toggle expanding the map canvas across the entire application interface.
- **Adaptive Dock Mirroring**: When the map is maximized, the map overlay bar relocates to the far right edge (mirroring the main left navigation bar).
- **Directional Flyouts**: Flyout overlay cards automatically expand to the left when docked on the far right in maximized mode, and expand to the right in standard view.

### 🪟 Smart Overlay Minimization & Hover Peek
- **Decluttering Minimization (`—`)**: Floating map overlays (Weather Radar, Space Weather, ADS-B Flight Radar, Route Inspector) collapse into sleek minimized tabs along the map edge.
- **Hover Peek Bridge**: Hovering over minimized overlay tabs reveals a 400ms preview bridge with smooth fading.
- **Interactive Pinning (`📌`)**: One-click pin button on peek cards allows restoring or locking cards directly back onto the active map canvas.

### 📡 Unified RF + MQTT Community Channel Decoding & 1-Click Join
- **Wire-Level AES Community Channel Decryption**: Automatically derives hashtag AES keys and decrypts regional traffic (e.g. `#thenorf`, `#northeast`) overheard across local RF or remote MQTT brokers.
- **1-Click Channel Join**: Detected community channel packets display a prompt offering users immediate 1-click addition to their active channel list.

---

## 🌟 What's New in v0.9.0

### ✈️ ADS-B Aircraft Type Filtering & Proximity Alert System
- **Interactive Aircraft Type Filtering**: Real-time filtering on both 2D and 3D flight radar overlays allowing users to toggle aircraft categories: Commercial, General Aviation, Military, Helicopters, Drones/UAVs, and Other.
- **Tactical 10-Mile Proximity Alerts**: Continuous proximity monitoring relative to the home station / observed location. When a watched aircraft category (e.g. Military) flies within 10 miles (16.1 km), the application sounds a tactical alert tone, highlights the entry, and automatically pops up its full telemetry details card.
- **Config Persistence**: Active category filters and proximity alert preferences persist across application restarts.

### 🏔️ 3D Map Viewshed & Digital Elevation (DEM) Integration
- **MapLibre 3D DEM Terrain & Pitch Controls**: Topographic relief mapping with digital elevation model integration for 3D terrain exploration.
- **Tactical 3D Altitude Cylinders**: Height-projected airspace corridors and trajectory beams.
- **Interactive Line-of-Sight & Elevation Profiles**: Visual RF line-of-sight analysis between mesh nodes, repeaters, and home station.

### 📦 Live Packet Feed & MQTT Disambiguation Hardening
- **Human-Readable Request & Control Routes**: Direct and anonymous request packets (`REQ`, `ANON_REQ`, `RESP`, `ACK`) now resolve both source and destination hashes against local contacts, rendering descriptive routes (e.g. `Node [95] ➔ Node [12] (via @Gateway)` or `Node [95] ➔ @Hexham East Repeater`) instead of bare uncontextualized hex hashes.
- **Observer & Gateway Attribution**: Automatically extracts gateway and observer identifiers from MQTT topics (`public/<region>/<gateway>/packets`) and JSON payloads.
- **Hop Chain Disambiguation**: Ingested MQTT packets execute sequential hop resolution through `resolve_hop_chain_with_candidates()`, mapping repeaters along the path to coordinates and contacts on the live map.
- **Visual HUD Separation**: Added distinct badge margins and CSS styling so hop counts, inferred markers, and node identifiers remain cleanly delineated.

---

## 🌟 What's New in v0.8.2

### 🕒 Local Timezone Display Alignment
- **Automatic System Timezone Formatting**: Resolved time display discrepancies where raw UTC strings or unlocalized datetimes were previously displayed 1 hour behind local time (such as BST / UTC+1).
  - **RF Packet Feed / Heard Floods**: Timestamps in the main packet feed table and Inspector now display converted local time (`%H:%M:%S`).
  - **Chat & Direct Messages**: Message bubbles, channel feeds, and room server logs now display accurate local send/receive times (`%H:%M`).
  - **Sidebar & Contact Cards**: Last heard indicators and tooltips accurately reflect local contact activity.
  - **Repeater Console**: Outgoing command entries and incoming repeater response telemetry timestamps are cleanly synchronized to local time.
  - **Path Inspector & Pixoo Renderer**: Packet route inspector and Pixoo matrix display show correct local timestamps.

### 🖱️ Map Overlay "Ghost Area" Barrier Removed
- **Unconstrained Top-Left Dragging**: Removed the legacy collision safe zone (`newLeft < 415 && newTop < 55`) left over from former top-left map buttons.
- Overlays including the Route Inspector, Space Weather, Weather Radar, and ADS-B traffic panels can now be dragged smoothly anywhere across the map surface, including the top-left corner.

### 🧭 Map Controls & HUD Usability Improvements
- **Network Activity Timeline**: Embedded map action buttons (`📍 Re-center`, `🧹 Reset Layers`, `⏳ Age Fade`, `🏔️ Topo / 🗺️ Canvas`) directly into the bottom timeline bar for a clean, unified control deck.
- **Timeline Enabled by Default**: Network Activity Timeline is now active by default as a permanent core feature, streamlining the Views toolbar.
- **Draggable Live Packet HUD & Legend**: Floating HUD feed and Map Legend are now freely draggable by their headers, with coordinates preserved across views.
- **HUD Readability**: Improved line spacing and vertical padding in the live packet feed ticker to prevent visual clipping.

---

## 🌟 What's New in v0.8.1

### 🗺️ CoreScope Ambiguous & Inferred Hop Path Visualization
- **Multi-State Hop Path Styling**: Visualizes packet routes across the mesh with clear distinction between confirmed and unverified trajectory steps:
  - **Solid Lines**: Confirmed RF hops with verified GPS coordinates and unique prefix matches.
  - **Dashed Lines (`[6, 8]`) with Amber Glow (`#FACC15`)**: Ambiguous hops resulting from 1-byte/2-byte prefix hash collisions where the relay was inferred via spatial proximity and neighbor graph heuristics.
  - **Fine-Dotted Lines (`[2, 6]`)**: Inferred trajectory steps where an intermediate repeater has unknown GPS coordinates or was bridged across MQTT/observer drops.
- **Dynamic 60 FPS Canvas Particle Beams**: Integrated dynamic dashing (`anim.isDashed`, `anim.isInferred`) directly into the HTML5 Canvas particle renderer so moving photon beams and fading contrails accurately reflect hop verification status.
- **Interactive Live Map Legend**: Added dedicated "HOP VERIFICATION" section in the Leaflet map overlay explaining the visual indicators.
- **CoreScope HUD Ticker Badges**: Added visual indicator badges to the live packet feed ticker (`⤍` for ambiguous hash collisions and `⋯` for inferred unmapped steps) with detailed tooltip breakdowns.
- **Static Message Path Visualization**: Updated `visualise_message_path` with per-hop verification tooltips and dynamic segment dashing.

---

## 🌟 What's New in v0.8.0 (EXPERIMENTAL)

### 🗺️ CoreScope Packet Routing & Multi-Hop Sequential Path Resolution
- **Sequential Multi-Hop Route Reconstruction**: Reconstructs complete physical travel routes across repeater chains using CoreScope's multi-hop logic (`[Sender] -> [Repeater 1] -> ... -> [Repeater N] -> [Local Station]`).
- **Wire Request & Trace Ingestion**: Decodes and traces over-the-air `REQ` (Data Request), `ANON_REQ` (Anonymous Request), `PATH` (Path Discovery), `TRACE`, `RESPONSE`, `ADVERT`, and `GRP_TXT` packets on both the live map and packet feed.
- **Graceful Fallback Routing**: If a transmitting node has no advertised GPS coordinates, the route dynamically starts at the first repeater with known coordinates, ensuring particle animations travel hop-by-hop rather than aborting.
- **Anti-Collision Hop Resolution**: Strict prefix and exact alias matching preventing short hex hash collisions (e.g. `71`) with node nicknames, guaranteeing accurate identification of intermediate repeaters across Cumbria, South Scotland, and Northern Ireland.
- **Live Feed Request Filtering**: Quick filter pill `[📥 Requests]` in the Live Feed table with dedicated payload icons (`📥 REQ`, `🛣️ PATH`, `📡 TRACE`, `📢 ADVERT`, `💬 GRP_TXT`, `✅ ACK`).

### 🚀 CoreScope Live Trace Map Engine & Traveling Particle Beams
- **60 FPS Canvas Particle Renderer**: Native implementation of CoreScope's HTML5 Canvas animation engine on Leaflet map (`animationsPane` at z-index 650).
- **Contrail Beams & White Leading Dots**: Multi-hop LoRa packet paths now travel sequentially node-to-node with glowing particle beams, white leading photon dots, and 15-second fading route contrails.
- **Radar Pulse Pings**: Expanding tactical double-ring radar pings at packet origin and destination nodes, with color-coded frequency badges matching packet types.

### 📦 Wire-Level Packet Decoder & Channel Decryptor
- **Full MeshCore Protocol Decoder**: Direct bitwise parsing of all 13 MeshCore payload types (`ADVERT`, `GRP_TXT`, `TXT_MSG`, `ACK`, `TRACE`, `PATH`, `CONTROL`, etc.), route types, and hop chains.
- **AES-128-ECB Message Decryption**: Decrypts group messages using standard channel keys (including default `#Public` and SHA-256 hashtag channels) with HMAC-SHA256 message integrity verification.
- **CoreScope Byte-by-Byte Field Breakdown**: Automatically generates detailed `Offset | Field | Value | Description` tables for any packet.

### ⚡ Live Packet Feed & Byte Inspector (Replaces Heard Floods)
- **Modern Live Feed Table**: Replaces the old heard floods view with an interactive, filterable packet stream styled with Discord dark aesthetics (`#1E1F22`, `#2B2D31`, `#313338`).
- **Quick Filter Pills & Search**: Instantly filter by packet type (`[All]`, `[⚡ Floods]`, `[📢 Adverts]`, `[💬 Chat]`, `[📡 Traces]`, `[✅ ACKs]`) or search by node nickname, hex ID, channel, or text content.
- **Collapsible Byte Inspector Drawer**: Click any packet to inspect its byte structure, decoded payload, and formatted hex dump with a `[📋 Copy Hex]` button.
- **Interactive BYOP (Bring Your Own Packet) Modal**: Paste raw hex bytes from radio consoles or MQTT logs into the `[📦 Decode Hex]` tool to inspect and map traces in real time.

### 🌐 MQTT Broker Ingest & Gateway Service
- **Multi-Broker Subscription**: Connects to local or remote MQTT brokers (CoreScope, meshcoretomqtt, or Meshtastic) subscribing to configurable topics (`meshcore/#`, `msh/#`, etc.).
- **Automatic Ingestion & Deduplication**: Ingests JSON packets and raw binary bytes with a rolling 5-second deduplication cache against local RF radio packets.
- **Gateway Forwarding Mode**: Option to publish local radio traffic out to MQTT brokers for community network monitoring.
- **Settings Tab**: Complete graphical controls in Settings for Broker Host, Port, Username, Password, TLS/SSL, Topics, and Gateway publishing.

---

## 📦 Previous Highlights (v0.7.1)


### 🛠️ Bug Fix: Room Server Context Menu
- **Resolved Right-Click Crash in Room Servers View**: Fixed a missing import (`NameError: name 'QMenu' is not defined` and `QApplication`) in [room_servers_view.py](file:///home/nicky/.gemini/antigravity-ide/scratch/meshcore-pixoo-tray/meshcore_tray/ui/room_servers_view.py).
- Right-clicking any room server entry now cleanly displays the full action menu:
  - ⭐ **Add to / Remove from Favorites**
  - 🗺️ **Show on Map**
  - ✈️ **Track ADS-B Around Room Server**
  - 🔑 **Enter / Edit Password...**
  - 📋 **Copy Node ID / Alias**
  - 🗑️ **Remove Room Server**

---

## 📦 Previous Highlights (v0.7.0)

### 🪟 Out-of-the-Box Windows Standalone Binary Fix
- **Platform Plugin Initialization Fix**: Resolved a critical issue where Windows executables failed to initialize Qt's platform plugin without manual PowerShell environment variables (`QT_QPA_PLATFORM=windows` or `-platform windows`).
- **Dynamic Platform Detection**: Corrected startup platform initialization in `main.py` to automatically detect Windows (`win32`) and default to the `windows` QPA platform plugin while preserving native Wayland/XCB on Linux and Cocoa on macOS.
- **PyInstaller Frozen Plugin Discovery**: Integrated automated runtime Qt plugin path resolution (`addLibraryPath`) so bundled `qwindows.dll` and WebEngine binaries load effortlessly.
- **Single Standalone Executable**: Packaged cleanly with a single canonical executable `MESHCORE-NAVIGATOR.exe` to avoid confusion.

### 🛰️ Real-Time Satellite Tracking & Pass Prediction
- **Live Orbital Propagation**: Track the International Space Station (ISS), Tiangong Space Station, NOAA Weather Satellites (NOAA 15/18/19), Meteor-M2 weather series, and amateur radio CubeSats in real time using high-precision SGP4 orbital mechanics and Keplerian two-line element sets (TLEs).
- **Interactive Polar Sky Track & Ground Tracks**: Displays real-time ground tracks on the Leaflet map and polar radar elevation/azimuth sky tracks indicating approaching satellite passes from your station's coordinates.
- **Doppler Shift Frequency Estimator**: Computes instantaneous Doppler frequency offset in Hz and kHz for VHF/UHF amateur radio downlinks and weather satellite imagery transponders.
- **Imagery & Blueprint Gallery**: High-resolution space-grade technical schematics, orbital photos, and real-time pass timelines.

### 🔗 Clickable HTML Link Parser in Chat & Consoles
- **Automatic Link Detection**: Chat messages, direct messages, room server boards, and repeater consoles now automatically recognize URLs (`http://`, `https://`, `ftp://`, `www.`, email addresses, and top-level domains).
- **Safe HTML & Visual Legibility**: Formatted in vivid cyan/blue (`#58A6FF`) with underline, soft break word-wrapping across card containers, and robust XSS protection.
- **One-Click Default Browser Launching**: Click any link directly to open it in your system's default browser while preserving mouse text selection.
- **Context Menu Integration**: Right-click chat bubbles to instantly **Open Link** or **Copy Link Address**.

### 🏢 Room Server Demotion Protection & BBS Enhancements
- **Permanent Node Role Guard**: Protected unbracketed room server aliases (such as `Navigator Room BBS M7NC`) from accidental demotion to client or repeater nodes when receiving OTA packets or testing CLI commands (`!help`, `!read`, `!info`).
- **Wire Type 3 Protocol Handling**: Full native support for MeshCore advertisement type 3 (`AdvType.ROOM`), automatic credential awareness, and self-healing SQLite schema synchronization.

### 🗺️ Amplified Activity Sizing & Leaflet Node Deletion
- **High-Contrast Activity Heatmap Sizing**: Dynamic sizing curve scales active repeaters and room servers up to **2.80x** with glowing multi-ring radiant halos and elevated z-index, while inactive nodes contract to **0.70x** at 30% opacity to minimize visual clutter.
- **Leaflet Popup Node Deletion**: Added a prominent red `🗑️ Delete Node` button in Leaflet map popups with a confirmation dialog, purging stale nodes and unlinking neighbors across SQLite in real time.

---

## 📦 Previous Highlights (v0.6.2)

### 💫 Hardware-Accelerated Transmission Path Dot Animation
- **Restored Dotted Path Animation**: Resolved an issue where vector paths rendered into the HTML5 Canvas bitmap buffer, leaving CSS keyframes inactive. Initialized a dedicated Leaflet SVG renderer (`visualisedSvgRenderer`) so the dotted lines smoothly animate along transmission paths.
- **Directional Flow to Message Recipient**: Verified coordinate vertices and SVG `stroke-dashoffset` periods so that transmission dots flow continuously forward from the transmitter through intermediate hops directly to the recipient node without stutter or jump.
- **Wider Hover Corridor**: Added a 28px transparent hit zone with `pointer-events: stroke` ensuring effortless hovering and instant tooltip inspection along any part of the route.
- **Outgoing Message Recipient Targeting**: Outgoing message visualisations now properly resolve the destination contact's coordinates and name, routing from the local station forward to the target recipient.

---

## 📦 Previous Highlights (v0.6.1)

### ⛰️ RF Line-of-Sight (LOS) Viewshed & Fresnel Zone Elevation Profiling
- **Real-Time Terrain Elevation Cross-Sections**: Perform high-precision point-to-point RF propagation surveys directly from the interactive map.
- **Fresnel Zone Ray Tracing**: Accurately computes Line-of-Sight ray trajectories and the 1st Fresnel Zone ellipse (60% and 100% clearance thresholds) across digital elevation terrain.
- **Antenna Height Presets**: Adjustable transmitter and receiver antenna elevations (**Ground 2m**, **Rooftop 8m**, **Mast 15m**) with live clearance/incursion margin reporting.
- **Radial LOS Viewshed Coverage**: Radial line-of-sight coverage simulation up to 25 km around repeaters and stations.

### 📡 Interactive Repeater Neighbor Topology Mapping
- **Radiating RF Links**: Click **"View Neighbors on Map"** in the Repeater Command Console to draw real-time RF propagation lines to all heard repeater stations.
- **Per-Link Signal Metrics**: Displays floating SNR badges (`-9.0 dB`, `-11.5 dB`, etc.) and radar pulse rings directly on the tactical map.

### 🛡️ Linux Display Server & NVIDIA Driver Mismatch Resilience
- **Native Wayland + XCB Fallback**: Default display platform updated to `wayland;xcb` for native Wayland compositing without XWayland context confusion.
- **Automatic NVIDIA Mismatch Safeguard**: Detects when package upgrades have installed newer NVIDIA user libraries before a system reboot, dynamically routing GLX context creation through Mesa (`__GLX_VENDOR_LIBRARY_NAME=mesa`) to prevent `GLOzone not found for unknown` crashes while keeping hardware acceleration fully active.

---

## 📦 Previous Highlights (v0.6.0)
 
### 🚀 Headline Feature: Asynchronous Startup Version Checker & Release Notifier
- **Automatic GitHub Release Checks**: On launch, MeshCore Navigator checks the official GitHub repository releases in the background. It is completely non-blocking with a strict 4-second timeout and rate-limit caching, ensuring zero impact on startup performance even when offline.
- **Interactive Splash Screen Update Prompt**:
  - When an update is detected, the splash screen pauses auto-dismissal and displays an update card with the new version badge and release title.
  - Direct **"📥 Download Update"** button opens the GitHub release download page in your default browser.
  - **"Remind Later"** button lets you bypass the update prompt and continue immediately into the app.
  - When up-to-date or offline, the splash screen auto-dismisses smoothly as usual (1.8s + map ready).
- **Fallback Top Notification Banner**: If the splash screen is disabled in user preferences, a slim, dismissable update banner appears directly above the main chat and map view.
- **Manual Checks in Settings**: Added a dedicated **"🚀 Software Updates & Releases"** card in the Settings → About tab. Check for updates on demand with live status indicators and direct links to release notes.
- **Configurable**: Easily toggle automated launch checks under Settings → General / Startup.

### 🛡️ Leaflet Map Resize & Chromium IPC Crash Hardening
- **Eliminated Map Maximize Freeze**: Fixed a critical crash where maximizing or resizing the map window with dense overlays active (such as Tropospheric Ducting forecasts) caused Chromium V8 to lock up at 100% CPU attempting to serialize the entire cyclic Leaflet `L.Map` object graph across the Mojo IPC bridge.
- **Centralized `run_js()` Execution**: All fire-and-forget JavaScript evaluations now safely append `void 0;`, ensuring sub-5ms viewport resizes and zero memory leakage.

---

## 📦 Previous Highlights (v0.5.0)

### 🏢 Headline Feature: Room Servers (BBS & Mesh Chatrooms)
- **3rd Dedicated Node Type**: MeshCore Room Servers are now first-class citizens alongside Companions and Repeaters across telemetry decoding, database models, and user interfaces.
- **How Room Servers Work**: Room servers advertise via `AdvType.ROOM` (0x03) or identifying tags (`[room]`, `[server]`, `-bbs`). Users can connect and authenticate with `!login <password>`, read public bulletin feeds, execute server commands (`!help`, `!read`, `!info`, `!status`, `!list`), and broadcast room messages.
- **Persistent Saved Credentials**: Passwords can be saved in SQLite (`room_credentials`) with automatic pre-fill and clear `🔑 Saved` status pills.
- **Dedicated Dual-Pane Console**: Added a primary navigation dock button (`btn_rooms`) positioned directly below Contacts/Companions:
  - **Left Pane**: Discovered room servers directory with search filtering, signal quality (SNR/RSSI), GPS positions, and saved-password status.
  - **Top Auth Card**: Host details, map/ADS-B shortcuts, password box with visibility eye toggle (👁️/🔒), Login/Logout controls, and quick action command buttons.
  - **Bottom Message Stream**: Real-time room server bulletin feed with sender styling, timestamps, and interactive message composer.

### 💎 45° Diamond Map Markers & Filter Mode
- **Diamond Geometry**: Room servers render as sharp 45-degree rotated diamonds on the interactive mesh map, distinguishing them from circular companion nodes and tactical radar repeaters.
- **Vibrant Magenta Theme**: Styled in high-contrast magenta (`#FF00FF`) by default with dynamic hover halo effects (`#FF55FF`), fully customizable in Settings (`Settings` → `🎨 Map Visualisation Colors`).
- **Dedicated Node Filter Mode**: Map node type cycler now includes `ROOMS` mode (`ALL` → `CLIENTS` → `REPEATERS` → `ROOMS`) with live count badges.

---

## 📦 Previous Highlights (v0.4.1)

### 📻 Canonical Channel Hash Matching & Firmware Sync
- **Deterministic `#` Canonicalization**: Channels are canonically formatted with a `#` prefix in SQLite storage and the radio driver, aligning SHA-256 channel hashes (`f9` for `#cumbria`, etc.) with over-the-air firmware packets.
- **Dynamic Hardware Slot Allocation**: When sending to or receiving on newly heard channels, the driver dynamically scans and allocates available hardware slots (1–7) or recycles the oldest non-favorite slot without losing messages.
- **Zero-Latency In-Memory Decryption**: Channel switching immediately registers cryptographic channel keys in the packet parser in-memory without waiting on serial locks, allowing instantaneous packet decryption.
- **Non-Blocking Channel Programming**: Hardware radio sync now enforces a 3.5s timeout with local fallback, preventing serial queue lockups and sluggish UI responsiveness during tab navigation.

### 👥 Precision Contact Resolution & Shadowing Fix
- **Eliminated False Substring Masking**: Fixed an issue where repeater nodes with short names (e.g. `M1`, `M6`) shadowed human companion/client nodes with similar names.
- **Strict Resolution Precedence**: Contact queries now follow an exact hierarchy (`Exact Node ID` → `Exact Alias` → `Public Key` → `Prefix Match` → `Substring Match`), prioritizing companion contacts over repeaters.
- **Dedicated Repeater Management**: Added explicit repeater flag toggling (`set_contact_repeater_status`) synchronized across both `contacts` and `neighbours` tables.

### 🌐 Out-of-the-Box RF Traffic & Map Overlay Resilience
- **Traffic Routes Defaulted ON**: Real-time packet routing paths (`show_paths`) are now enabled by default and linked to the primary RF Observer / Watcher mode (`show_rf_links`).
- **Overlay & Dock Hardening**: Resolved channel switching edge cases across the map HUD, chat streams, and sidebar channel lists.

---

## 📦 Previous Highlights (v0.4.0)

- **Procedural User Avatars & Style Switcher**: Over 180,000 deterministic Cyberpunk Radio Droid faces and bilateral Cyber Initials framed in circuit brackets across 10 neon palettes.
- **Tactical Radar Repeaters**: Infrastructure repeater nodes receive procedural radar constellation avatars with concentric range rings and orbital satellite blips.
- **Map Loading HUD & Startup Controls**: Redesigned centered map initialization screen with 36px emerald spinner and stage progress bar.
- **Sleek Vector Line Navigation**: High-contrast white line vector icons for Observer traffic, Heatmap, Thunderstorms, ADS-B, and Space Weather.
