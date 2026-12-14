export const releases=Object.values(import.meta.glob('../data/annual/*.json',{eager:true,import:'default'})) as any[]
export const latestYear=Math.max(...releases.map(d=>d.year))
