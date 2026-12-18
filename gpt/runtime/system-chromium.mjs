// Local test configuration: preserve the project's runner and assertions, use
// the machine's Chromium instead of a Playwright CDN download blocked by policy.
import { createRequire } from 'node:module';
const require = createRequire('/workspace/261128_report/package.json');
const { chromium } = require('playwright');
const launch = chromium.launch.bind(chromium);
chromium.launch = (options = {}) => launch({ ...options, executablePath: '/usr/bin/chromium' });
