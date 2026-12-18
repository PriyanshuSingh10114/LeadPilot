import {defineConfig} from '@playwright/test'
export default defineConfig({timeout:90000,use:{baseURL:'http://localhost:3000',channel:process.env.BROWSER_CHANNEL},webServer:[
{command:'python -m uvicorn backend.main:app --port 8000',cwd:'..',port:8000},
{command:'node node_modules/next/dist/bin/next start -H 127.0.0.1',port:3000}
]})
