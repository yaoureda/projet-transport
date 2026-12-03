// Imports
const { MongoClient } = require("mongodb");

// Variables globales
const MONGO_URI = process.env.MONGO_URI;
const MONGO_DB = process.env.MONGO_DB;

// Initialisation
const client = new MongoClient(MONGO_URI);
const db = client.db(MONGO_DB);
const locations = db.collection("locations");

// Connexion à MongoDB
async function connectDB() {

    await client.connect();

    await locations.createIndex(
        { label: 1 },
        { unique: true }
    );

    console.log("Connected to MongoDB");
}

// Exports
module.exports = { connectDB, locations };