import { getMigrations } from "better-auth/db/migration";
import { auth, pool } from "./auth.mjs";

let target;
try {
  target = new URL(process.env.AUTH_DATABASE_URL);
} catch {
  throw new Error("Koneksi database identitas demo belum valid.");
}
const expectedDatabase = process.argv[2];
if (!["postgres:", "postgresql:"].includes(target.protocol)
    || !["127.0.0.1", "localhost", "[::1]"].includes(target.hostname)
    || target.searchParams.has("host") || target.searchParams.has("hostaddr")
    || !expectedDatabase || decodeURIComponent(target.pathname.slice(1)) !== expectedDatabase) {
  throw new Error("Pilih database identitas demo lokal dan cantumkan namanya sebagai argumen.");
}
try {
  const migration = await getMigrations(auth.options);
  await migration.runMigrations();
  console.log("Skema identitas demo siap.");
} catch {
  process.exitCode = 1;
  console.error("Migrasi identitas demo gagal. Periksa akses database lokal.");
} finally {
  await pool.end();
}
