// Cost sensitivity for one common weekly issue. All labor and prices are hypotheses.
export function monthlyCost({review=45,refresh=10,delivery=10,support=30,hourly=60,
  service=15,issues=52/12,seconds=17.644401,computeHourly=1}={}){
  if(![review,refresh,delivery,support,hourly,service,issues,seconds,computeHourly]
    .every(x=>Number.isFinite(x)&&x>=0))throw Error('Use finite nonnegative inputs')
  const hours=((review+refresh+delivery)*issues+support)/60
  const labor=hours*hourly
  const compute=seconds*issues*computeHourly/3600
  return {hours,labor,service,compute,total:labor+compute+service}
}
