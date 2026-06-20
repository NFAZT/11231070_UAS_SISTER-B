import http from 'k6/http';
import { check, sleep } from 'k6';
import { randomItem } from 'https://jslib.k6.io/k6-utils/1.4.0/index.js';

export const options = {
  vus: 5,
  duration: '30s',
};

function buildEvent(i) {
  const topic = randomItem(['auth', 'billing', 'orders', 'search']);
  return {
    topic,
    event_id: `k6-${__VU}-${i % 25}`,
    timestamp: new Date().toISOString(),
    source: 'k6',
    payload: { value: i, vu: __VU },
  };
}

export default function () {
  const events = Array.from({ length: 20 }, (_, i) => buildEvent(i));
  const res = http.post('http://host.docker.internal:8080/publish', JSON.stringify({ events }), {
    headers: { 'Content-Type': 'application/json' },
  });
  check(res, { 'status is 200': (r) => r.status === 200 });
  sleep(1);
}
