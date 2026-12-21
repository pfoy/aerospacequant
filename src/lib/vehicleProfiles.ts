import {LAUNCH_VEHICLES} from '../data/launch_vehicles'

// Keep the legacy model inputs intact. Align the public cards with the
// configuration and destination documented in each vehicle's review.
export const vehicles = LAUNCH_VEHICLES.map(vehicle => {
  switch (vehicle.slug) {
    case 'vulcan-centaur': return {...vehicle, payloadGtoKg:14500}
    case 'neutron': return {...vehicle, payloadGtoKg:null}
    case 'firefly-alpha': return {...vehicle, payloadSsoKg:630}
    case 'sls': return {...vehicle, payloadGtoKg:null}
    default: return vehicle
  }
})
