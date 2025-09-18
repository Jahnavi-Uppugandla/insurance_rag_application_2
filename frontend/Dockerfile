FROM node:16-alpine

WORKDIR /app

# Copy package files first
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy source code (but package.json is already there)
COPY src/ ./src/
COPY public/ ./public/

# Expose port
EXPOSE 3000

# Start the application
CMD ["npm", "start"]
