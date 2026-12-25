// Outpost holidays: a small surprise at Christmas. A string of lights around the screen on
// December 24 and 25, and a little tree on December 25 in the forecast as soon as it is in view.
// Sets data-holiday="christmas" on <html> while the lights are up; style.css (and any theme) colors
// them with --holiday-1 to --holiday-4.
//
// OUTPOST_HOLIDAYS=false turns it off. For testing, add ?holiday=christmas to the address to see it
// on any day (with no December 25 in the forecast, the first day gets the tree), or ?holiday=off.

(function (root) {
    "use strict";

    const SVG = "http://www.w3.org/2000/svg";
    const LIGHTS_DAYS = ["12-24", "12-25"];
    const TREE_DAY = "12-25";
    const COLORS = 4;            // as many as style.css has --holiday-N colors
    const BULBS_PER_SPAN = COLORS;
    const DEPTH = 23;            // px from the edge to the tip of the lowest bulb, at size 1
    const SPAN = 150;            // px between the hooks the wire hangs from, at size 1

    // The month and day at the location, as "12-25" (no zone: the viewer's own)
    function monthDay(date, timeZone) {
        const parts = new Intl.DateTimeFormat("en-US", {
            month: "2-digit", day: "2-digit", calendar: "gregory", numberingSystem: "latn",
            ...(timeZone ? { timeZone } : {}),
        }).formatToParts(date);
        const part = (type) => parts.find((item) => item.type === type).value;
        return `${part("month")}-${part("day")}`;
    }

    // "on" or "off" from the address, else "auto" (the date decides), or "off" from the server
    function mode(config, search) {
        const asked = new URLSearchParams(search || "").get("holiday");
        if (asked === "christmas") return "on";
        if (asked === "off") return "off";
        return config && config.ui && config.ui.holidays === false ? "off" : "auto";
    }

    function lightsUp(date, timeZone, choice) {
        return choice === "on" || (choice === "auto" && LIGHTS_DAYS.includes(monthDay(date, timeZone)));
    }

    // Which of the forecast's days ("2026-12-25") gets the tree, as an index, or -1
    function treeIndex(days, choice) {
        if (choice === "off") return -1;
        const index = days.findIndex((day) => typeof day === "string" && day.slice(5) === TREE_DAY);
        return index === -1 && choice === "on" && days.length ? 0 : index;
    }

    // The wire and bulbs around a width x height screen. The wire sags between hooks on the edge;
    // every bulb points inward. The lights are sized to stay in the page's margin (px).
    function strand(width, height, margin) {
        const size = Math.min(1.2, Math.max(0.5, Math.min(margin / DEPTH, Math.min(width, height) / 700)));
        const hook = 2 * size;
        const sag = 8 * size;
        const edges = [
            { length: width, angle: 0, at: (along, depth) => [along, depth] },
            { length: height, angle: 90, at: (along, depth) => [width - depth, along] },
            { length: width, angle: 180, at: (along, depth) => [width - along, height - depth] },
            { length: height, angle: 270, at: (along, depth) => [depth, height - along] },
        ];
        const round = (point) => point.map((value) => Math.round(value * 10) / 10);
        const bulbs = [];
        let wire = "";
        for (const { length, angle, at } of edges) {
            const spans = Math.max(1, Math.round(length / (SPAN * size)));
            const step = length / spans;
            wire += `M${round(at(0, hook)).join(" ")}`;
            for (let span = 0; span < spans; span++) {
                wire += `Q${round(at((span + 0.5) * step, hook + 2 * sag)).join(" ")} ${round(at((span + 1) * step, hook)).join(" ")}`;
                for (let bulb = 0; bulb < BULBS_PER_SPAN; bulb++) {
                    // The next edge's first bulb has the corner to itself
                    if (span === spans - 1 && bulb === BULBS_PER_SPAN - 1) continue;
                    const t = (bulb + 0.5) / BULBS_PER_SPAN;
                    const [x, y] = round(at((span + t) * step, hook + 4 * t * (1 - t) * sag));
                    bulbs.push({ x, y, angle, color: bulb % COLORS });
                }
            }
        }
        return { size, wire, bulbs };
    }

    // Each bulb's own rhythm, in seconds: how often it dims, and a head start so they don't begin together
    function twinkle(random = Math.random) {
        const duration = 5 + random() * 9;
        return { duration, delay: -random() * duration };
    }

    function svg(name, attributes, ...children) {
        const element = root.document.createElementNS(SVG, name);
        for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
        element.append(...children);
        return element;
    }

    // The page's margin on screen: 28 px, or 14 on small screens and in compact themes such as ink
    function pageMargin() {
        const main = root.document.querySelector("main");
        return parseFloat(root.getComputedStyle(main).getPropertyValue("--pad-base")) || 14;
    }

    // One group per color; every bulb twinkles by itself (style.css, not with reduced effects)
    function drawLights(box) {
        const width = box.clientWidth;
        const height = box.clientHeight;
        if (!width || !height) return;
        const { size, wire, bulbs } = strand(width, height, pageMargin());
        const groups = Array.from({ length: COLORS }, (_, color) => svg("g", { class: `holiday-bulbs holiday-bulbs-${color + 1}` }));
        for (const { x, y, angle, color } of bulbs) {
            const light = svg("g", { class: "holiday-light", transform: `translate(${x} ${y}) rotate(${angle}) scale(${size})` },
                svg("circle", { class: "holiday-halo", cx: 0, cy: 7, r: 9 }),
                svg("path", { class: "holiday-bulb", d: "M-2.5 3C-5 7-3 11 0 13C3 11 5 7 2.5 3Z" }),
                svg("rect", { class: "holiday-cap", x: -2.5, y: -0.5, width: 5, height: 4 }));
            const { duration, delay } = twinkle();
            light.style.animationDuration = `${duration.toFixed(2)}s`;
            light.style.animationDelay = `${delay.toFixed(2)}s`;
            groups[color].append(light);
        }
        box.replaceChildren(svg("svg", { width, height, viewBox: `0 0 ${width} ${height}` },
            svg("path", { class: "holiday-wire", d: wire }), ...groups));
    }

    let watchers = [];

    // Puts the lights up or takes them down; safe to call every minute
    function apply(config, timeZone, now = new Date()) {
        const box = root.document.getElementById("holidayLights");
        const up = lightsUp(now, timeZone, mode(config, root.location.search));
        if (up === !box.hidden) return;
        box.hidden = !up;
        if (up) {
            root.document.documentElement.dataset.holiday = "christmas";
            drawLights(box);
            // Another theme can have another margin
            const themes = new MutationObserver(() => drawLights(box));
            themes.observe(root.document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
            watchers = [themes];
            if (typeof ResizeObserver !== "undefined") {
                const size = new ResizeObserver(() => drawLights(box));
                size.observe(box);
                watchers.push(size);
            }
        } else {
            delete root.document.documentElement.dataset.holiday;
            watchers.forEach((watcher) => watcher.disconnect());
            watchers = [];
            box.replaceChildren();
        }
    }

    // The tree beside the weather icon on December 25
    function tree() {
        const bauble = (color, cx, cy) => svg("circle", { class: `holiday-bauble-${color}`, cx, cy, r: 1.4 });
        return svg("svg", { class: "holiday-tree", viewBox: "0 0 24 32", role: "img", "aria-label": "Christmas Day" },
            svg("path", { class: "holiday-branches", d: "M12 4L18 12H15L20 19H16L22 27H2L8 19H4L9 12H6Z" }),
            svg("rect", { class: "holiday-trunk", x: 10, y: 27, width: 4, height: 4 }),
            svg("path", { class: "holiday-star", d: "M12 0L13.2 2.8L16 4L13.2 5.2L12 8L10.8 5.2L8 4L10.8 2.8Z" }),
            bauble(1, 11, 11.5), bauble(2, 14, 17), bauble(4, 9, 18), bauble(1, 7, 24.5), bauble(2, 12, 23), bauble(4, 17, 24.5));
    }

    const api = { monthDay, mode, lightsUp, treeIndex, strand, twinkle, apply, tree };

    root.OutpostHoliday = api;

    if (typeof module !== "undefined" && module.exports) {
        module.exports = api;
    }
})(typeof window !== "undefined" ? window : globalThis);
