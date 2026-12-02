import { betterAuth } from "better-auth";
import { username } from "better-auth/plugins";
import pg from "pg";

if (!process.env.AUTH_DATABASE_URL || (process.env.BETTER_AUTH_SECRET || "").length < 32) {
  throw new Error("Siapkan koneksi PostgreSQL auth dan secret privat minimal 32 karakter.");
}
export const pool = new pg.Pool({ connectionString: process.env.AUTH_DATABASE_URL });
export const auth = betterAuth({
  database: pool,
  secret: process.env.BETTER_AUTH_SECRET,
  baseURL: "http://127.0.0.1:3031",
  emailAndPassword: { enabled: true, autoSignIn: false },
  plugins: [username({ minUsernameLength: 4, maxUsernameLength: 32 })],
});
