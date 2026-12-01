// Claude buddy scene: picks the frame for the state and the time, then lays the
// weather on top. Shared by the PC Pulse applet (GJS) and the seo-tool header
// pill (browser): tools/buddy_frames.py pastes this file, after the frames,
// between the BUDDY FRAMES markers of both. Plain ES5, no host APIs.
//
// buddyScene(state, wx, ms) -> array of BUDDY_H strings, BUDDY_W characters each.
// buddySky(wx, ms) -> null or { top, bottom, ground } colours to paint behind it.
//   state: "busy" | "waiting" | "idle" | "sleep"
//   wx:    null or { kind: clear|partly|cloud|fog|rain|snow|storm, day: bool, temp: degrees C }
//   ms:    a clock in milliseconds (Date.now())
// Paint each character with BUDDY_PAL ("B" is the body colour, "." is empty).

var BUDDY_PAL = {
    B: "#D97757", K: "#E9987B", N: "#B65E41", E: "#261812", H: "#B07A45", M: "#D6DDE6", m: "#8D96A3", P: "#785434",
    S: "#FFE066", s: "rgba(255,224,102,0.55)", Z: "rgba(232,238,248,0.9)", "!": "#FFD54F",
    G: "#1B1F2A", g: "#9FB4E0",                                   // sunglasses, glint
    U: "#FFC83D", u: "rgba(255,200,61,0.65)",                     // sun, rays
    O: "#ECE6C6",                                                 // moon
    C: "rgba(238,242,248,0.95)", c: "rgba(176,186,202,0.95)",     // cloud, cloud underside
    R: "rgba(110,180,255,0.9)", W: "rgba(246,249,255,0.95)",      // rain, snow
    L: "#FFF27A", F: "rgba(214,220,228,0.55)",                    // lightning, fog
    T: "rgba(255,255,225,0.95)", t: "rgba(255,255,225,0.4)",      // star bright, dim
    D: "rgba(140,205,255,0.95)",                                  // sweat drop
    X: "#2A2F3A", Y: "#12324A", Q: "#7CE08A", q: "#E9987B", k: "#B8C0CC",   // laptop
    V: "#3FAE7C", v: "#2B7D58", o: "#C0683F", l: "#6CC24A", f: "#FF8FB1",   // watering can, pot, plant, flower
};

// Sky behind the scene: [top, bottom] gradient by weather and time of day, and the ground strip.
var BUDDY_SKIES = {
    day: ["#3F8FDB", "#93C9F2"], partly: ["#4F93CF", "#9CC4E6"], cloud: ["#66778E", "#97A4B6"],
    rain: ["#405064", "#64738A"], storm: ["#232A36", "#414B5C"], snow: ["#6F86A2", "#A6B6CA"],
    fog: ["#6C7680", "#98A1AA"], night: ["#0A1330", "#22355E"],
    cloud_n: ["#18202E", "#303B4D"], rain_n: ["#121925", "#283241"], storm_n: ["#0E121A", "#252C38"],
    snow_n: ["#243046", "#435067"], fog_n: ["#262B33", "#454B55"],
};

// null when there is no weather: the scene is then drawn without a sky.
function buddySky(wx, ms) {
    if (!wx || !wx.kind) return null;
    var night = wx.day === false, k = wx.kind;
    var key = (k === "clear" || k === "partly") ? (night ? "night" : k === "clear" ? "day" : "partly")
        : (night ? k + "_n" : k);
    var s = BUDDY_SKIES[key] || BUDDY_SKIES.cloud;
    var ground = k === "snow" ? "#E6ECF4" : night ? "#1E2E1A" : (k === "rain" || k === "storm") ? "#3D5A2C" : "#5C8C38";
    var f = ms % 4500;
    if (k === "storm" && (f < 110 || (f > 190 && f < 280))) return { top: "#B9C2D3", bottom: "#E4E9F1", ground: ground };
    return { top: s[0], bottom: s[1], ground: ground };
}

var BUDDY_WORK = [["work0", 380], ["work1", 150], ["work2", 280], ["work3", 220]];
var BUDDY_JOB_MS = 20000;   // while working, switch job (hammer, laptop, watering) every 20 s

function buddyFrameName(state, ms) {
    if (state === "busy") {
        var job = Math.floor(ms / BUDDY_JOB_MS) % 3, jt = ms % BUDDY_JOB_MS;
        if (job === 1) return "type" + (Math.floor(ms / 170) % 4);
        if (job === 2) return "water" + Math.min(4, Math.floor(jt / 4000)) + (Math.floor(ms / 240) % 2);
        var cycle = 0, i;
        for (i = 0; i < BUDDY_WORK.length; i++) cycle += BUDDY_WORK[i][1];
        var t = ms % cycle;
        for (i = 0; i < BUDDY_WORK.length; i++) { if (t < BUDDY_WORK[i][1]) return BUDDY_WORK[i][0]; t -= BUDDY_WORK[i][1]; }
        return "work0";
    }
    if (state === "waiting") return ms % 900 < 550 ? "wait" : "wait_off";
    if (state === "sleep") return "sleep" + (Math.floor(ms / 700) % 3);
    // idle: blink, a run of foot taps, blink, a hop, every 9 s
    var c = ms % 9000;
    if (c >= 1800 && c < 1950) return "blink";
    if (c >= 4500 && c < 5700) return Math.floor((c - 4500) / 150) % 2 ? "tap_right" : "tap_left";
    if (c >= 7000 && c < 7150) return "blink";
    if (c >= 8200 && c < 8500) return "hop";
    return "idle";
}

var BUDDY_CLOUD = ["..CCC..", ".CCCCCC", "ccccccc"];
var BUDDY_SUN = [".UU.", "UUUU", "UUUU", ".UU."];
var BUDDY_MOON = [".OO", "O..", ".OO"];
var BUDDY_BOLT = [[23, 0], [23, 1], [22, 2], [22, 3], [23, 4], [24, 4], [23, 5], [23, 6]];
var BUDDY_STARS = [[1, 0], [16, 0], [20, 1], [22, 4], [26, 4], [18, 3], [21, 0]];

function buddyScene(state, wx, ms) {
    var W = BUDDY_W, H = BUDDY_H, x, y, i;
    var src = BUDDY[buddyFrameName(state, ms)] || BUDDY.idle;
    var g = [];
    for (y = 0; y < H; y++) g.push(src[y].split(""));
    function bg(px, py, ch) { if (px >= 0 && px < W && py >= 0 && py < H && g[py][px] === ".") g[py][px] = ch; }
    function fg(px, py, ch) { if (px >= 0 && px < W && py >= 0 && py < H) g[py][px] = ch; }
    function shape(rows, ox, oy) {
        for (var r = 0; r < rows.length; r++)
            for (var k = 0; k < rows[r].length; k++) if (rows[r].charAt(k) !== ".") bg(ox + k, oy + r, rows[r].charAt(k));
    }
    var kind = wx ? wx.kind : null, day = !wx || wx.day !== false;
    var temp = wx && typeof wx.temp === "number" ? wx.temp : null;
    var clearish = kind === "clear" || kind === "partly";

    // the critter's top row, found from its body column (it hops and squashes)
    var top = -1;
    for (y = 0; y < H; y++) if ("BKNE".indexOf(g[y][5]) >= 0) { top = y; break; }

    // sunglasses on a clear day
    if (top >= 0 && clearish && day) {
        // pixel shades: a bar across the eye line, a lens under each eye, a glint on each lens
        var ey = top + 2;
        for (x = 4; x <= 13; x++) fg(x, ey, "G");
        for (x = 4; x <= 6; x++) fg(x, ey + 1, "G");
        for (x = 11; x <= 13; x++) fg(x, ey + 1, "G");
        fg(5, ey + 1, "g"); fg(12, ey + 1, "g");
    }

    // shivering in the cold, in bursts while idle
    if (temp !== null && temp <= 8 && state === "idle" && ms % 3000 < 800 && Math.floor(ms / 90) % 2) {
        for (y = 0; y < H; y++) {
            var row = g[y], out = row.slice();
            for (x = 0; x <= 17; x++) if ("BKNEGg".indexOf(row[x]) >= 0) out[x] = ".";
            for (x = 17; x >= 0; x--) if ("BKNEGg".indexOf(row[x]) >= 0 && x + 1 < W) out[x + 1] = row[x];
            g[y] = out;
        }
    }

    // sky
    if (clearish && day) {
        shape(BUDDY_SUN, 23, 0);
        var rays = Math.floor(ms / 600) % 2
            ? [[22, 0], [27, 0], [22, 3], [27, 3], [21, 4], [24, 5]]
            : [[21, 1], [21, 2], [27, 1], [27, 2], [24, 4], [25, 4]];
        for (i = 0; i < rays.length; i++) bg(rays[i][0], rays[i][1], "u");
    }
    if (clearish && !day) {
        shape(BUDDY_MOON, 24, 0);
        for (i = 0; i < BUDDY_STARS.length; i++) {
            var tw = Math.floor(ms / 350 + i * 3) % 7;
            if (tw < 4) bg(BUDDY_STARS[i][0], BUDDY_STARS[i][1], tw < 2 ? "T" : "t");
        }
    }
    if (kind === "partly" || kind === "cloud" || kind === "rain" || kind === "storm") {
        var span = W + 8;
        shape(BUDDY_CLOUD, Math.floor(ms / 650) % span - 6, 0);
        if (kind !== "partly") shape(BUDDY_CLOUD, Math.floor(ms / 900 + 17) % span - 6, 1);
    }
    if (kind === "fog") {
        var rowsF = [2, 5, 8];
        for (i = 0; i < rowsF.length; i++)
            for (x = 0; x < W; x++) if ((x + Math.floor(ms / 420) * (i % 2 ? -1 : 1) + i * 2 + 600) % 6 < 3) bg(x, rowsF[i], "F");
    }

    // falling weather
    if (kind === "rain" || kind === "storm") {
        var cols = kind === "storm" ? [0, 2, 5, 8, 11, 14, 16, 19, 22, 25, 27] : [1, 5, 9, 13, 17, 21, 24, 27];
        var speed = kind === "storm" ? 55 : 80;
        for (i = 0; i < cols.length; i++) {
            var dy = Math.floor(ms / speed + i * 7) % (H + 3) - 2;
            bg(cols[i], dy, "R"); bg(cols[i], dy + 1, "R");
        }
    }
    if (kind === "snow") {
        for (i = 0; i < 14; i++) {
            var sx = (i * 2 + 1 + Math.round(Math.sin(ms / 700 + i))) % W;
            var sy = Math.floor(ms / 260 + i * 5) % (H + 1) - 1;
            bg(sx, sy, "W");
        }
    }
    if (kind === "storm") {
        var f = ms % 4500;
        if (f < 110 || (f > 190 && f < 280))
            for (i = 0; i < BUDDY_BOLT.length; i++) fg(BUDDY_BOLT[i][0], BUDDY_BOLT[i][1], "L");
    }

    // sweat when it is hot
    if (temp !== null && temp >= 28 && top >= 0) {
        var d = ms % 2400;
        if (d < 900) bg(15, top + 1 + Math.floor(d / 300), "D");
    }

    var rows = [];
    for (y = 0; y < H; y++) rows.push(g[y].join(""));
    return rows;
}
