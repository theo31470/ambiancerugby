/**
 * Adresse publique du site pour une requête (https://ambiance-rugby.fr).
 * Derrière le serveur web (Caddy), Next.js ne connaît que son adresse interne (localhost:3000) :
 * on lit donc l'en-tête que le serveur web transmet. Repli : NEXT_PUBLIC_SITE_URL.
 */
export function origine(headers: Headers): string {
  const hote = (headers.get("x-forwarded-host") ?? headers.get("host") ?? "").split(",")[0].trim();
  if (!hote || /^(localhost|127\.0\.0\.1|0\.0\.0\.0)(:\d+)?$/.test(hote) && process.env.NODE_ENV === "production") {
    return (process.env.NEXT_PUBLIC_SITE_URL ?? "https://ambiance-rugby.fr").replace(/\/$/, "");
  }
  const local = /^(localhost|127\.0\.0\.1)(:\d+)?$/.test(hote);
  const proto = (headers.get("x-forwarded-proto") ?? (local ? "http" : "https")).split(",")[0].trim();
  return `${proto}://${hote}`;
}
