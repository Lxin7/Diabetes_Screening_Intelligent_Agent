FROM node:20-alpine

WORKDIR /app

# 依赖
COPY package.json package-lock.json* ./
RUN npm install

# 源码
COPY . .

EXPOSE 3000

CMD ["npm", "start"]
