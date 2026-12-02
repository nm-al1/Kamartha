import { createServer } from "node:http";
import { toNodeHandler } from "better-auth/node";
import { auth } from "./auth.mjs";

const handle = toNodeHandler(auth);
const paths = new Set(["sign-up/email", "sign-in/username", "change-password", "sign-out"]
  .map(path => "/api/auth/" + path));
createServer((request, response) => {
  if (request.method === "GET" && request.url === "/health") {
    response.writeHead(204).end();
    return;
  }
  if (request.method !== "POST" || !paths.has(request.url)) {
    response.writeHead(404).end();
    return;
  }
  handle(request, response);
}).listen(3031, "127.0.0.1");
