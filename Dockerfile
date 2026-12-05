# Сборка образа для локального запуска (см. docker-compose.yml).
# На Render используется runtime: node и команды npm install / npm start.
FROM node:22-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci --omit=dev

COPY . .

ENV NODE_ENV=production
ENV PORT=3000

EXPOSE 3000

CMD ["npm", "start"]
