// Local test configuration: preserve the project's runner and assertions, use
// the machine's Chromium instead of a Playwright CDN download blocked by policy.
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
const require = createRequire(resolve(process.cwd(), 'package.json'));
const { chromium } = require('playwright');
const launch = chromium.launch.bind(chromium);
chromium.launch = (options = {}) => launch({ ...options, executablePath: '/usr/bin/chromium' });
