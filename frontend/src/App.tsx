import { Route, Routes } from 'react-router-dom'

import Navbar from './components/Navbar'
import HomePage from './pages/HomePage'
import ProgramListPage from './pages/ProgramListPage'
import ProgramDetailPage from './pages/ProgramDetailPage'
import ComparePage from './pages/ComparePage'
import AIAssistantPage from './pages/AIAssistantPage'

function App() {
  return (
    <>
      <Navbar />

      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/programs" element={<ProgramListPage />} />
        <Route
          path="/programs/:id"
          element={<ProgramDetailPage />}
        />
        <Route
          path="/compare"
          element={<ComparePage />}
        />
        <Route
          path="/ai-assistant"
          element={<AIAssistantPage />}
        />
      </Routes>

    </>
  )
}

export default App