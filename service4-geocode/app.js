// Imports
const express = require("express");
const { geocode } = require("./geocoding");

// Initialisation
const app = express();
const PORT = 3005;

// Endpoint de géocodage
// GET http://localhost:3005/geocode?q=Gare de nantes
app.get("/geocode", async (req, res) => {

    const q = req.query.q;

    if (typeof q !== "string" || !q.trim()) {
        return res.status(400).json({
            error: "Missing or invalid address"
        });
    }

    try {
        const result = await geocode(q);
        return res.json(result);

    } catch (error) {
        return res.status(502).json({
            error: "Geocoding failed"
        });
    }
});

// Lancement du serveur
app.listen(PORT, "0.0.0.0", () => {
    console.log(`Geocoding service running on port ${PORT}`);
});