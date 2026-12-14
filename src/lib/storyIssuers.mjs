// Use explicit company names. Short tickers like PL, BA and GE can be ordinary words.
export const issuerNames={
  BA:'Boeing',RTX:'RTX|Raytheon Technologies',LMT:'Lockheed Martin',GD:'General Dynamics',
  GE:'GE Aerospace',NOC:'Northrop Grumman',LHX:'L3Harris|L3 Harris',HII:'Huntington Ingalls|HII',
  TDG:'TransDigm',PLTR:'Palantir',KTOS:'Kratos Defense|Kratos',RKLB:'Rocket Lab',
  ASTS:'AST SpaceMobile',PL:'Planet Labs',LUNR:'Intuitive Machines',RDW:'Redwire',
  BKSY:'BlackSky',IRDM:'Iridium Communications',VSAT:'Viasat',ECHO:'EchoStar',AVAV:'AeroVironment'
}
export function storyIssuers(title){
  return Object.entries(issuerNames).map(([ticker,names])=>{
    const index=title.search(new RegExp('\\b(?:'+names+')\\b','i'))
    return {ticker,index}
  }).filter(r=>r.index>=0).sort((a,b)=>a.index-b.index).map(r=>r.ticker)
}
