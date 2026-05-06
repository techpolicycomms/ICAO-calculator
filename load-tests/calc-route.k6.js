/**
 * k6 load test for /v1/calc/route.
 *
 * Run:
 *   k6 run --vus 100 --duration 30s --env API_BASE_URL=https://icec.example load-tests/calc-route.k6.js
 *
 * The §13 Phase-9 acceptance bar is 1 000 concurrent /calc/route requests
 * with p95 < 250 ms.
 */
import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  vus: Number(__ENV.VUS || 100),
  duration: __ENV.DURATION || "30s",
  thresholds: {
    http_req_failed: ["rate<0.005"],
    http_req_duration: ["p(95)<250"],
  },
};

const BASE = __ENV.API_BASE_URL || "http://localhost:8000";
const TOKEN = __ENV.ICEC_TOKEN || "";

const ROUTES = [
  ["JFK", "LHR", "Y"],
  ["LHR", "DXB", "C"],
  ["FRA", "SIN", "Y"],
  ["DXB", "SIN", "C"],
  ["CDG", "JFK", "W"],
  ["NRT", "LAX", "Y"],
  ["SYD", "LHR", "C"],
];

export default function () {
  const [origin, destination, cabin] = ROUTES[Math.floor(Math.random() * ROUTES.length)];
  const res = http.post(
    `${BASE}/v1/calc/route`,
    JSON.stringify({ origin, destination, cabin, passengers: 1 }),
    {
      headers: {
        "Content-Type": "application/json",
        "Authorization": TOKEN ? `Bearer ${TOKEN}` : "",
      },
    },
  );
  check(res, {
    "status 200 or 401": (r) => r.status === 200 || r.status === 401,
  });
  sleep(0.1);
}
