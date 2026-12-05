// Strict, narrowly scoped artifact curation transaction.
export function applyCuration(data, request) {
  const fail = message => { throw new Error(message); };
  if (!request || request.schema !== 'citl-artifact-publish-v1' || data.schema_version !== 1 || !Array.isArray(data.artifacts)) fail('Invalid schema');
  const { changes, featured_order: order, base_featured_order: baseline } = request;
  if (!Array.isArray(changes) || !Array.isArray(order) || !Array.isArray(baseline) || changes.length > 1000) fail('Invalid publication request');
  const ids = new Map(data.artifacts.map(a => [a.id, a]));
  if (ids.size !== data.artifacts.length) fail('Invalid registry: duplicate IDs');
  const valid = new Set(['standard','featured','archived','hidden']);
  const currentOrder = data.artifacts.filter(a => a.display === 'featured').sort((a,b)=>(a.pin_order||0)-(b.pin_order||0)).map(a=>a.id);
  const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  if (!same(currentOrder,baseline)) fail('Conflict: featured ordering changed; reload and review');
  const seen = new Set();
  for (const c of changes) {
    if (!c || !ids.has(c.anchor) || seen.has(c.anchor) || !valid.has(c.display) || !valid.has(c.base_display)) fail('Invalid or duplicate artifact change');
    seen.add(c.anchor);
    if (ids.get(c.anchor).display !== c.base_display) fail('Conflict: artifact display changed; reload and review');
  }
  const next = structuredClone(data);
  const nextIds = new Map(next.artifacts.map(a=>[a.id,a]));
  for (const c of changes) { const a=nextIds.get(c.anchor); a.display=c.display; if(c.display!=='featured') a.pin_order=0; }
  const featured = next.artifacts.filter(a=>a.display==='featured').map(a=>a.id);
  if (order.length!==featured.length || new Set(order).size!==order.length || order.some(id=>!featured.includes(id))) fail('Featured order does not match resulting featured set');
  order.forEach((id,i)=>{nextIds.get(id).pin_order=i+1;});
  return next;
}
