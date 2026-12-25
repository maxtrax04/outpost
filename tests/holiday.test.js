// Tests for web/holiday.js. Run with: TZ=UTC node --test tests/holiday.test.js
const test = require("node:test");
const assert = require("node:assert/strict");
const holiday = require("../web/holiday.js");

const at = (time) => new Date(time);

test("the lights are up on December 24 and 25 only", () => {
    const up = (time) => holiday.lightsUp(at(time), "UTC", "auto");
    assert.equal(up("2026-12-23T23:59:00Z"), false);
    assert.equal(up("2026-12-24T00:00:00Z"), true);
    assert.equal(up("2026-12-25T23:59:00Z"), true);
    assert.equal(up("2026-12-26T00:00:00Z"), false);
    assert.equal(up("2026-07-25T12:00:00Z"), false);
    assert.equal(up("2031-12-25T12:00:00Z"), true);
});

test("the day is the location's, not the viewer's", () => {
    const time = at("2026-12-23T15:00:00Z"); // already the 24th in Tokyo
    assert.equal(holiday.lightsUp(time, "Asia/Tokyo", "auto"), true);
    assert.equal(holiday.lightsUp(time, "America/Los_Angeles", "auto"), false);
    assert.equal(holiday.monthDay(time, null), "12-23");
});

test("the server setting turns it off; the address wins over it", () => {
    const off = { ui: { holidays: false } };
    assert.equal(holiday.mode({}, ""), "auto");
    assert.equal(holiday.mode({ ui: { holidays: true } }, "?theme=ink"), "auto");
    assert.equal(holiday.mode(off, ""), "off");
    assert.equal(holiday.mode(off, "?holiday=christmas"), "on");
    assert.equal(holiday.mode({}, "?holiday=off"), "off");
    assert.equal(holiday.lightsUp(at("2026-12-25T12:00:00Z"), "UTC", "off"), false);
    assert.equal(holiday.lightsUp(at("2026-07-01T12:00:00Z"), "UTC", "on"), true);
});

test("the tree goes on December 25", () => {
    const days = ["2026-12-23", "2026-12-24", "2026-12-25", "2026-12-26"];
    assert.equal(holiday.treeIndex(days, "auto"), 2);
    assert.equal(holiday.treeIndex(days, "on"), 2);
    assert.equal(holiday.treeIndex(days, "off"), -1);
    assert.equal(holiday.treeIndex(["2026-07-01", null], "auto"), -1);
    assert.equal(holiday.treeIndex(["2026-07-01"], "on"), 0); // previewed out of season
    assert.equal(holiday.treeIndex([], "on"), -1);
});

test("each bulb twinkles at its own pace, already under way", () => {
    assert.deepEqual(holiday.twinkle(() => 0.5), { duration: 9.5, delay: -4.75 });
    for (let i = 0; i < 100; i++) {
        const { duration, delay } = holiday.twinkle();
        assert.ok(duration >= 5 && duration <= 14 && delay <= 0 && delay >= -duration);
    }
});

test("the lights go all the way around, inside the page's margin", () => {
    for (const [width, height, margin] of [[390, 844, 14], [800, 480, 14], [1280, 800, 14], [1280, 800, 28], [3840, 2160, 28]]) {
        const { bulbs, size, wire } = holiday.strand(width, height, margin);
        assert.ok(!/NaN|undefined/.test(wire));
        assert.deepEqual([...new Set(bulbs.map((bulb) => bulb.angle))], [0, 90, 180, 270]);
        for (const { x, y } of bulbs) {
            const depth = Math.min(x, y, width - x, height - y);
            assert.ok(depth >= 0 && depth + 13 * size <= margin + 0.1, `${width}x${height}: ${depth}px in`);
        }
        const counts = [0, 1, 2, 3].map((color) => bulbs.filter((bulb) => bulb.color === color).length);
        assert.ok(Math.max(...counts) - Math.min(...counts) <= 4, `uneven colors: ${counts}`); // a corner each
    }
});
