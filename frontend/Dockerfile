FROM node:18-alpine
WORKDIR /app

COPY frontend/package*.json ./
RUN npm install --production

COPY frontend /app

RUN npm run build

EXPOSE 5173
CMD ["npx", "vite", "preview", "--port", "5173", "--host"]
