### Tests avec Insomnia sans Authentification

Les requêtes suivantes utilisent la méthode **GET**.

#### 1. Itinéraire par défaut

```http
http://localhost:5002/route
```

#### 2. Itinéraire en voiture avec des parcs

```http
http://localhost:5002/route?src=imt+atlantique+nantes&dst=gare+de+nantes&types=PARK&profile=car&p=30
```

#### 3. Itinéraire à pied avec des toilettes

```http
http://localhost:5002/route?src=imt+atlantique+nantes&dst=gare+de+nantes&types=TOILET&profile=foot&p=20
```

#### 4. Itinéraire à pied avec des parcs et des toilettes

```http
http://localhost:5002/route?src=imt+atlantique+nantes&dst=gare+de+nantes&types=PARK,TOILET&profile=foot&p=50
```

#### 5. Itinéraire sans détour

```http
http://localhost:5002/route?src=imt+atlantique+nantes&dst=gare+de+nantes&types=PARK&profile=car&p=0
```