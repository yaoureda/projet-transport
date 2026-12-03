FROM node:24-alpine

WORKDIR /app

COPY package*.json ./

RUN npm ci --omit=dev

COPY app.js geocoding.js db.js ./

EXPOSE 3005

CMD ["node", "app.js"]