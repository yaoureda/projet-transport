// GÉOCODAGE (CONVERTIR UN NOM EN COORDONNÉES VIA L'API IGN)

// Variables globales
const GEOCODE_URL = "https://data.geopf.fr/geocodage/search";       // API géocodage IGN
const NANTES_CITYCODE = "44109";                                    // limitation à la ville de Nantes 
const TIMEOUT = 20000;                                              // temps d'attente max avant réponse 

// Fonction de géocodage
async function geocode(req) {

    // Paramètres
    const params = new URLSearchParams({
        q: req,
        index: "address,poi",
        citycode: NANTES_CITYCODE
    });

    // Réponse
    const response = await fetch(`${GEOCODE_URL}?${params}`, {
        signal: AbortSignal.timeout(TIMEOUT)
    });

    if (!response.ok) {
        throw new Error("IGN API error");
    }

    // Résultats
    const data = await response.json();
    const features = data.features;

    // Si aucun résultat
    if (features.length === 0) {
        return null;
    }

    const [lon, lat] = features[0].geometry.coordinates;
    const props = features[0].properties;

    return {
        label: props.label || props.toponym,
        lat: lat,
        lon: lon
    };
}

module.exports = { geocode };