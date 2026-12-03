// Imports
const express = require("express");
const { geocode } = require("./geocoding");
const { connectDB, locations } = require("./db");

// Initialisation
const app = express();
const PORT = 3005;

// Endpoint de géocodage
// GET http://localhost:3005/geocode?label=gare de nantes
app.get("/geocode", async (req, res) => {

    const label = req.query.label;

    if (typeof label !== "string" || !label.trim()) {
        return res.status(400).json({
            error: "Missing or invalid label"
        });
    }

    try {
        const result = await geocode(label);
        return res.json(result);

    } catch (error) {
        console.error(error);

        return res.status(502).json({
            error: "Geocoding failed"
        });
    }
});

// Endpoint de récupération de tous les lieux
// GET http://localhost:3005/locations
app.get("/locations", async (req, res) => {

    try {
        const result = await locations.find(
            {},
            { projection: { _id: 0 } }
        ).toArray();

        return res.json(result);

    } catch (error) {
        console.error(error);

        return res.status(500).json({
            error: "Failed to retrieve locations"
        });
    }
});

// Lancement du serveur
async function start() {

    await connectDB();

    app.listen(PORT, "0.0.0.0", () => {
        console.log(`Geocoding service running on port ${PORT}`);
    });
}

start().catch(error => {
    console.error(error);
    process.exit(1);
});