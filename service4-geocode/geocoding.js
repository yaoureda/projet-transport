// Imports
const { locations } = require("./db");

// Variables globales
const GEOCODE_URL = "https://data.geopf.fr/geocodage/search";  // API géocodage IGN
const NANTES_CITYCODE = "44109";                               // limitation à la ville de Nantes
const TIMEOUT = 20000;                                         // temps d'attente max avant réponse 

// Fonction de géocodage
async function geocode(label) {

    // Recherche dans MongoDB
    const cached = await locations.findOne({ label: label });

    if (cached) {

        console.log("Cache hit:", label);

        return {
            label: cached.label,
            lat: cached.lat,
            lon: cached.lon
        };
    }

    console.log("Cache miss:", label);

    // Paramètres de la requête IGN
    const params = new URLSearchParams({
        q: label,
        index: "address,poi",
        citycode: NANTES_CITYCODE
    });

    // Appel à l'API IGN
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

    const result = {
        label: label,
        lat: lat,
        lon: lon
    };

    // Enregistrement dans MongoDB
    await locations.updateOne(
        { label: label },
        { $set: result },
        { upsert: true }
    );

    return result;
}

// Exports
module.exports = { geocode };