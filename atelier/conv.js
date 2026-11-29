const topo=require('topojson-client');const fs=require('fs');
const l10=JSON.parse(fs.readFileSync('node_modules/world-atlas/land-10m.json'));
fs.writeFileSync('/home/claude/land10.geojson',JSON.stringify(topo.feature(l10,l10.objects.land)));
const c10=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-10m.json'));
fs.writeFileSync('/home/claude/countries10.geojson',JSON.stringify(topo.feature(c10,c10.objects.countries)));
fs.writeFileSync('/home/claude/borders10.geojson',JSON.stringify(topo.mesh(c10,c10.objects.countries,(a,b)=>a!==b)));
