// Claude buddy scene: picks the frame for the state and the time, and from 1 Dec to
// 6 Jan puts a Santa hat on the critter and a little tree beside it. Shared by the
// PC Pulse applet (GJS) and the seo-tool header pill (browser): tools/buddy_frames.py
// pastes this file, after the frames, between the BUDDY FRAMES markers of both.
// Plain ES5, no host APIs. No weather (Puneet 2026-12-07: "remove the weather thing
// completely").
//
// buddyScene(state, ms) -> array of BUDDY_H strings, all the same length: BUDDY_W
//   characters, or BUDDY_W + BUDDY_XMAS_W in the Christmas season. Hosts size their
//   drawing from rows[0].length, so the tree comes and goes by itself.
//   state: "busy" | "waiting" | "idle" | "sleep"
//   ms:    a clock in milliseconds (Date.now())
// Paint each character with BUDDY_PAL ("B" is the body colour, "." is empty).

var BUDDY_PAL = {
    B: "#D97757", K: "#E9987B", N: "#B65E41", E: "#261812", H: "#B07A45", M: "#D6DDE6", m: "#8D96A3", P: "#785434",
    S: "#FFE066", s: "rgba(255,224,102,0.55)", Z: "rgba(232,238,248,0.9)", "!": "#FFD54F",
    G: "#1B1F2A", g: "#9FB4E0",                                   // sunglasses, glint
    R: "rgba(110,180,255,0.9)",                                   // water drops
    X: "#2A2F3A", Y: "#12324A", Q: "#7CE08A", q: "#E9987B", k: "#B8C0CC",   // laptop
    V: "#3FAE7C", v: "#2B7D58", o: "#C0683F", l: "#6CC24A", f: "#FF8FB1",   // watering can, pot, plant, flower
    x: "#E0313B", w: "#F4F6FA",                                   // Santa hat, its fur and pompom
    e: "#2E9E57", a: "#1E6E3D", J: "#7A4B2A",                     // tree, unlit light, trunk
    I: "#FFE066", i: "rgba(255,224,102,0.35)",                    // star, star twinkling
    r: "#FF4D4D", y: "#FFC83D", b: "#5AB8FF", p: "#FF7AD9",       // tree lights
};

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

// ---- Christmas: 1 Dec to 6 Jan ----------------------------------------------
// Puneet 2026-12-07 chose the Santa hat over the "never decorate the critter" rule.
// Kept to a few bold shapes: the pill is about 72 x 22 px.

var BUDDY_XMAS_TREE = [
    "....I...",
    "....e...",
    "...eee..",
    "..eeeee.",
    "...eee..",
    "..eeeee.",
    ".eeeeeee",
    "..eeeee.",
    ".eeeeeee",
    "....J...",
    "....J...",
];
var BUDDY_XMAS_W = BUDDY_XMAS_TREE[0].length;
var BUDDY_XMAS_LIGHTS = [[4, 2], [5, 4], [3, 5], [6, 6], [4, 7], [2, 8]];
var BUDDY_XMAS_GLOW = ["r", "y", "b", "p"];

function buddyIsXmas(ms) {
    var d = new Date(ms);
    return d.getMonth() === 11 || (d.getMonth() === 0 && d.getDate() <= 6);
}

// g: the frame as an array of character arrays, BUDDY_W wide. Adds the hat in place
// and returns the rows widened with the tree.
function buddyXmas(g, ms) {
    var W = BUDDY_W, H = BUDDY_H, x, y, i;
    function on(px, py, ch) { if (px >= 0 && px < W && py >= 0 && py < H && g[py][px] !== "E") g[py][px] = ch; }

    // Santa hat on the head's top rows, found each frame because the critter hops and squashes.
    var top = -1, eyes = H;
    for (y = 0; y < H && top < 0; y++) if (g[y].indexOf("B") >= 0) top = y;
    for (y = Math.max(top, 0); y < H && eyes === H; y++) if (g[y].indexOf("E") >= 0) eyes = y;
    if (top >= 0) {
        var x0 = g[top].indexOf("B"), x1 = g[top].lastIndexOf("B");
        var brim = Math.max(top, Math.min(eyes - 1, top + 1));
        for (y = top; y < brim; y++) for (x = x0; x <= x1; x++) on(x, y, "x");
        for (x = x0 - 1; x <= x1 + 1; x++) on(x, brim, "w");
        if (top > 0) {
            for (x = x0 + 4; x <= x0 + 9; x++) on(x, top - 1, "x");
            on(x0 + 10, top - 1, "w");
        } else {
            on(x1 + 1, top, "w");   // no room above on a hop: the tip flops to the side
        }
    }

    var n = BUDDY_XMAS_GLOW.length, rows = [];
    for (y = 0; y < H; y++) {
        var t = BUDDY_XMAS_TREE[y].split("");
        for (i = 0; i < BUDDY_XMAS_LIGHTS.length; i++) {
            if (BUDDY_XMAS_LIGHTS[i][1] !== y) continue;
            // each light changes colour every 1.6 s and now and then goes dark for a moment
            var dark = (Math.floor(ms / 400) + i * 7) % 13 === 0;
            t[BUDDY_XMAS_LIGHTS[i][0]] = dark ? "a" : BUDDY_XMAS_GLOW[(i + Math.floor(ms / 1600)) % n];
        }
        if (y === 0 && ms % 3000 < 300) t[4] = "i";   // the star twinkles
        rows.push(g[y].join("") + t.join(""));
    }
    return rows;
}

function buddyScene(state, ms) {
    var src = BUDDY[buddyFrameName(state, ms)] || BUDDY.idle;
    if (!buddyIsXmas(ms)) return src.slice();
    var g = [];
    for (var y = 0; y < BUDDY_H; y++) g.push(src[y].split(""));
    return buddyXmas(g, ms);
}
