// Run: npm install world-atlas@2 topojson-client@3 && node tools/worldmap.js > /tmp/paths.json
// (then wrap it as worldmap.json, with an "_about" line saying where it comes from)
// Pew's six regions from Natural Earth's 1:110m countries (public domain, via world-atlas),
// merged per region, as SVG paths in degrees: x = lon + 180, y = 84 - lat.
const t = require("world-atlas/countries-110m.json");
const topo = require("topojson-client");
const R = {
  north_america: "124 840 304",
  middle_east: "732 729 376 422 275 788 012 400 784 634 414 368 512 364 760 792 887 682 504 818 434",
  europe: "643 578 250 752 112 804 616 040 348 498 642 440 428 233 276 100 300 008 191 756 442 056 528 620 724 372 380 208 826 352 031 268 051 705 246 703 203 196 070 807 688 499 N.Cyprus Kosovo",
  latin_america: "484 858 076 068 604 170 591 188 558 340 222 320 084 862 328 740 218 630 388 192 332 214 044 238 032 152 600 780",
  sub_saharan_africa: "834 180 706 404 148 710 426 716 072 516 686 466 478 204 562 566 120 768 288 384 324 624 430 694 854 140 178 266 226 894 454 508 748 024 108 450 270 232 231 262 Somaliland 800 646 728",
  asia_pacific: "242 398 860 598 360 626 548 116 764 418 104 704 408 410 496 356 050 064 524 586 004 762 417 795 540 090 554 036 144 156 158 608 458 096 392",
};
const geoms = t.objects.countries.geometries;
const used = new Set();
const out = {}, moved = [];
for (const [region, ids] of Object.entries(R)) {
  const want = new Set(ids.split(" "));
  const gs = geoms.filter(g => want.has(g.id) || want.has((g.properties.name || "").replace(/ /g, "")) || want.has(g.properties.name));
  gs.forEach(g => used.add(g));
  const merged = topo.merge(t, gs);
  const parts = [];
  for (const poly of merged.coordinates) for (let ring of poly) {
    // a ring across the date line: its western part moved east (clipped at the edge)
    if (ring.some(([lon]) => lon > 170) && ring.some(([lon]) => lon < -170))
      ring = ring.map(([lon, lat]) => [lon < -150 ? lon + 360 : lon, lat]);
    let last = null, d = "";
    for (const [lon, lat] of ring) {
      if (lat < -56) continue;
      const p = [Math.round((lon + 180) * 2) / 2, Math.round((84 - lat) * 2) / 2];
      const key = p.join(",");
      if (key === last) continue;
      d += (d ? "L" : "M") + p[0] + " " + p[1];
      last = key;
    }
    if (d.split("L").length > 3) {
      // France's French Guiana is in Latin America-Caribbean
      if (region === "europe" && ring[0][0] < -30) moved.push(d + "Z"); else parts.push(d + "Z");
    }
  }
  out[region] = parts.join("");
}
out.latin_america += moved.join("");
const missing = geoms.filter(g => !used.has(g)).map(g => g.properties.name);
console.error("not in a region:", missing.join(", "));
console.log(JSON.stringify(out));
