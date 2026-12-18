// Local-only fixture server for inspecting a built app without production IAP.
// Never exposes real company data; the repository e2e runner supplies fake APIs.
import { startServer } from '/workspace/261128_report/e2e/server.mjs';
const server = await startServer();
console.log(server.url);
for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, async () => { await server.close(); process.exit(0); });
