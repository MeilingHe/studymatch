import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'

import App from './App.tsx'
import './index.css'

import './styles/navbar.css'
import './styles/home.css'
import './styles/programs.css'
import './styles/program-detail.css'
import './styles/compare.css'
import './styles/states.css'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
)