import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'

// --- DATADOG RUM ---
import { datadogRum } from '@datadog/browser-rum';
import { reactPlugin } from '@datadog/browser-rum-react';
datadogRum.init({
  applicationId: '89607d2d-03df-44b1-b002-25986a7c7bcc',
    clientToken: 'pub96243fa5b4329e98759017b9f11f0208',
    site: 'datadoghq.com',
    service:'grocery-ai-frontend',
    env: 'production',
  // Specify a version number to identify the deployed version of your application in Datadog 
  version: '1.0.0',
  sessionSampleRate: 100,
  sessionReplaySampleRate: 20,
  trackUserInteractions: true,
  trackResources: true,
  trackLongTasks: true,
  defaultPrivacyLevel: 'mask-user-input',
  plugins: [reactPlugin({ router: true })]
});

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
