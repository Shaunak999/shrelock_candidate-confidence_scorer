import { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import './App.css'

const API_BASE_URL = import.meta.env.DEV ? '/api' : 'http://127.0.0.1:8000'

const getApiErrorMessage = (err, action) => {
  if (err.code === 'ERR_NETWORK' || err.message === 'Network Error') {
    return `${action}: cannot reach the backend. Start it with "uvicorn app:app --reload" from the backend folder.`
  }
  return `${action}: ${err.message}`
}

const SCENARIOS = [
  { id: 'scenario_1_normal', name: 'Normal Interview', description: 'Standard interview scenario' },
  { id: 'scenario_2_wrong_name', name: 'Wrong Name', description: 'Candidate uses different name' },
  { id: 'scenario_3_cameraoff', name: 'Camera Off', description: 'Candidate has camera disabled' },
  { id: 'scenario_4_similar_names', name: 'Similar Names', description: 'Interviewer has similar name' },
  { id: 'scenario_5_candidate_joins_late', name: 'Late Join', description: 'Candidate joins late' }
]

const PARTICIPANT_COLORS = {
  P1: '#10b981', // Emerald
  P2: '#a855f7', // Purple
  P3: '#0ea5e9', // Sky Blue
  P4: '#f59e0b', // Amber
  P5: '#ef4444'  // Red
}

function App() {
  const [mode, setMode] = useState('simulation')
  const [selectedScenario, setSelectedScenario] = useState('scenario_1_normal')
  
  // Snapshot mode states
  const [snapshotResults, setSnapshotResults] = useState(null)
  const [snapshotLoading, setSnapshotLoading] = useState(false)
  const [snapshotError, setSnapshotError] = useState(null)

  // Simulation mode states
  const [timeline, setTimeline] = useState(null)
  const [simulationLoading, setSimulationLoading] = useState(false)
  const [simulationError, setSimulationError] = useState(null)
  const [currentTickIndex, setCurrentTickIndex] = useState(0)
  const [isPlaying, setIsPlaying] = useState(false)
  const [playbackSpeed, setPlaybackSpeed] = useState(1) // 1x, 2x, 5x, 10x

  const eventFeedRef = useRef(null)
  const tickDuration = 1000 / playbackSpeed

  const resetSimulationState = () => {
    setIsPlaying(false)
    setTimeline(null)
    setCurrentTickIndex(0)
  }

  // Scroll event feed to bottom when tick changes
  useEffect(() => {
    if (eventFeedRef.current) {
      eventFeedRef.current.scrollTop = eventFeedRef.current.scrollHeight
    }
  }, [currentTickIndex])

  // Playback timer effect
  useEffect(() => {
    if (!timeline || !isPlaying || currentTickIndex >= timeline.length - 1) return

    const timer = setTimeout(() => {
      const nextIndex = currentTickIndex + 1
      setCurrentTickIndex(nextIndex)
      if (nextIndex >= timeline.length - 1) {
        setIsPlaying(false)
      }
    }, tickDuration)

    return () => clearTimeout(timer)
  }, [isPlaying, timeline, currentTickIndex, tickDuration])

  // Run single snapshot identification
  const handleIdentifySnapshot = async () => {
    setSnapshotLoading(true)
    setSnapshotError(null)
    try {
      const response = await axios.get(`${API_BASE_URL}/identify?scenario=${selectedScenario}`)
      setSnapshotResults(response.data)
    } catch (err) {
      setSnapshotError(getApiErrorMessage(err, 'Failed to fetch static analysis'))
    } finally {
      setSnapshotLoading(false)
    }
  }

  // Load and start simulation timeline
  const handleStartSimulation = async () => {
    if (timeline) {
      if (currentTickIndex >= timeline.length - 1) {
        setCurrentTickIndex(0)
      }
      setIsPlaying(true)
      return
    }

    setSimulationLoading(true)
    setSimulationError(null)
    try {
      const response = await axios.get(`${API_BASE_URL}/simulation/timeline?scenario=${selectedScenario}`)
      setTimeline(response.data)
      setCurrentTickIndex(0)
      setIsPlaying(true)
    } catch (err) {
      setSimulationError(getApiErrorMessage(err, 'Failed to load simulation event stream'))
    } finally {
      setSimulationLoading(false)
    }
  }

  const handlePauseSimulation = () => {
    setIsPlaying(false)
  }

  const handleResetSimulation = () => {
    setIsPlaying(false)
    setCurrentTickIndex(0)
  }

  const handleStepForward = () => {
    if (timeline && currentTickIndex < timeline.length - 1) {
      setCurrentTickIndex(prev => prev + 1)
    }
  }

  const handleStepBackward = () => {
    if (timeline && currentTickIndex > 0) {
      setCurrentTickIndex(prev => prev - 1)
    }
  }

  const currentTick = timeline ? timeline[currentTickIndex] : null
  const currentResults = currentTick ? currentTick.results : null
  const currentEvents = timeline ? timeline.slice(0, currentTickIndex + 1) : []

  // Custom SVG line chart rendering (Enterprise Dashboard Dark style)
  const renderConfidenceChart = () => {
    if (!timeline || timeline.length === 0) return null

    const width = 500
    const height = 200
    const paddingLeft = 40
    const paddingRight = 15
    const paddingTop = 15
    const paddingBottom = 25

    const plotWidth = width - paddingLeft - paddingRight
    const plotHeight = height - paddingTop - paddingBottom

    const allParticipants = Array.from(
      new Set(
        timeline.flatMap(tick => tick.results.ranking.map(r => r.participant_id))
      )
    )

    const minSec = timeline[0].seconds
    const maxSec = timeline[timeline.length - 1].seconds
    const secRange = maxSec - minSec || 1

    const getX = (sec) => {
      const pct = (sec - minSec) / secRange
      return paddingLeft + pct * plotWidth
    }

    const getY = (confidence) => {
      const pct = confidence / 100
      return paddingTop + plotHeight - pct * plotHeight
    }

    return (
      <svg width="100%" height="100%" viewBox={`0 0 ${width} ${height}`} className="dashboard-svg-chart">
        {/* Horizontal grid lines */}
        {[0, 25, 50, 75, 100].map(val => {
          const y = getY(val)
          return (
            <g key={val}>
              <line
                x1={paddingLeft}
                y1={y}
                x2={width - paddingRight}
                y2={y}
                stroke="#1f2937"
                strokeWidth="1"
                strokeDasharray="4 4"
              />
              <text
                x={paddingLeft - 8}
                y={y + 3}
                textAnchor="end"
                fontSize="9"
                fill="#6b7280"
                fontWeight="500"
              >
                {val}%
              </text>
            </g>
          )
        })}

        {/* X axis grid and labels */}
        {[minSec, minSec + secRange / 2, maxSec].map((sec, idx) => {
          const x = getX(sec)
          const mins = Math.floor(Math.abs(sec) / 60)
          const secs = Math.floor(Math.abs(sec) % 60)
          const sign = sec < 0 ? '-' : ''
          const label = `${sign}${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`

          return (
            <g key={idx}>
              <line
                x1={x}
                y1={paddingTop}
                x2={x}
                y2={height - paddingBottom}
                stroke="#1f2937"
                strokeWidth="1"
                strokeDasharray="4 4"
              />
              <text
                x={x}
                y={height - paddingBottom + 14}
                textAnchor="middle"
                fontSize="9"
                fill="#6b7280"
                fontWeight="500"
              >
                {label}
              </text>
            </g>
          )
        })}

        {/* Axis border lines */}
        <line
          x1={paddingLeft}
          y1={paddingTop}
          x2={paddingLeft}
          y2={height - paddingBottom}
          stroke="#374151"
          strokeWidth="1"
        />
        <line
          x1={paddingLeft}
          y1={height - paddingBottom}
          x2={width - paddingRight}
          y2={height - paddingBottom}
          stroke="#374151"
          strokeWidth="1"
        />

        {/* Vertical scrubber indicator */}
        {currentTick && (
          <line
            x1={getX(currentTick.seconds)}
            y1={paddingTop}
            x2={getX(currentTick.seconds)}
            y2={height - paddingBottom}
            stroke="#0ea5e9"
            strokeWidth="1"
            strokeDasharray="2 2"
          />
        )}

        {/* Data Series lines */}
        {allParticipants.map(pId => {
          const points = []
          for (let i = 0; i <= currentTickIndex; i++) {
            const tick = timeline[i]
            const rankItem = tick.results.ranking.find(r => r.participant_id === pId)
            if (rankItem) {
              points.push({
                x: getX(tick.seconds),
                y: getY(rankItem.confidence)
              })
            }
          }

          if (points.length === 0) return null

          const pathData = points.map((p, idx) => `${idx === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ')
          const color = PARTICIPANT_COLORS[pId] || '#6b7280'

          return (
            <g key={pId}>
              <path
                d={pathData}
                fill="none"
                stroke={color}
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
              {points.length > 0 && (
                <circle
                  cx={points[points.length - 1].x}
                  cy={points[points.length - 1].y}
                  r="3.5"
                  fill={color}
                  stroke="#111827"
                  strokeWidth="1.5"
                />
              )}
            </g>
          )
        })}
      </svg>
    )
  }

  // Circular SVG Confidence Gauge component
  const renderConfidenceGauge = (confidence) => {
    const radius = 45
    const strokeWidth = 6
    const circumference = 2 * Math.PI * radius
    const offset = circumference - (confidence / 100) * circumference
    const color = confidence >= 80 ? '#10b981' : confidence >= 50 ? '#f59e0b' : '#ef4444'

    return (
      <div className="gauge-container">
        <svg width="110" height="110" className="gauge-svg">
          {/* Background circle */}
          <circle
            cx="55"
            cy="55"
            r={radius}
            fill="transparent"
            stroke="#1f2937"
            strokeWidth={strokeWidth}
          />
          {/* Progress circle */}
          <circle
            cx="55"
            cy="55"
            r={radius}
            fill="transparent"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap="round"
            transform="rotate(-90 55 55)"
            style={{ transition: 'stroke-dashoffset 0.3s ease, stroke 0.3s ease' }}
          />
        </svg>
        <div className="gauge-text" style={{ color }}>
          <span className="gauge-value">{confidence.toFixed(1)}%</span>
          <span className="gauge-label">confidence</span>
        </div>
      </div>
    )
  }

  return (
    <div className="dashboard-app">
      {/* Premium minimal header */}
      <header className="dashboard-header">
        <div className="header-brand">
          <h1>SHERLOCK</h1>
          <p>Real-Time Candidate Identification System</p>
        </div>
        
        <div className="header-tabs">
          <button 
            className={`tab-btn ${mode === 'simulation' ? 'active' : ''}`}
            onClick={() => {
              setMode('simulation')
              resetSimulationState()
            }}
          >
            Timeline Simulation
          </button>
          <button 
            className={`tab-btn ${mode === 'snapshot' ? 'active' : ''}`}
            onClick={() => {
              setMode('snapshot')
              resetSimulationState()
            }}
          >
            Snapshot Analysis
          </button>
        </div>
      </header>

      <main className="dashboard-main">
        {/* Scenario Selection */}
        <section className="dashboard-section scenario-selection">
          <div className="section-header">
            <h2>Scenario Select</h2>
          </div>
          <div className="scenarios-list">
            {SCENARIOS.map(sc => (
              <button
                key={sc.id}
                className={`scenario-btn-card ${selectedScenario === sc.id ? 'active' : ''}`}
                onClick={() => {
                  setSelectedScenario(sc.id)
                  resetSimulationState()
                }}
              >
                <span className="sc-name">{sc.name}</span>
                <span className="sc-desc">{sc.description}</span>
              </button>
            ))}
          </div>
        </section>

        {/* SIMULATION MODE VIEW */}
        {mode === 'simulation' && (
          <div className="dashboard-simulation-grid">
            
            {/* Left/Main Column: Scored states & Timeline chart */}
            <div className="dashboard-column-left">
              
              {/* Playback Control Box */}
              <div className="panel playback-panel">
                <div className="playback-controls">
                  <div className="buttons-group">
                    <button 
                      className="btn-control icon" 
                      onClick={handleStepBackward} 
                      disabled={!timeline || currentTickIndex === 0}
                    >
                      |&#9664;
                    </button>

                    {isPlaying ? (
                      <button className="btn-control pause-btn" onClick={handlePauseSimulation}>
                        Pause
                      </button>
                    ) : (
                      <button 
                        className="btn-control play-btn" 
                        onClick={handleStartSimulation}
                        disabled={simulationLoading}
                      >
                        {simulationLoading ? 'Loading...' : timeline ? 'Play' : 'Start Simulation'}
                      </button>
                    )}

                    <button 
                      className="btn-control icon" 
                      onClick={handleStepForward} 
                      disabled={!timeline || currentTickIndex === timeline.length - 1}
                    >
                      &#9654;|
                    </button>

                    <button 
                      className="btn-control reset-btn" 
                      onClick={handleResetSimulation} 
                      disabled={!timeline || currentTickIndex === 0}
                    >
                      Reset
                    </button>
                  </div>

                  {timeline && (
                    <div className="speed-group">
                      <span>Speed:</span>
                      {[1, 2, 5, 10].map(speed => (
                        <button
                          key={speed}
                          className={`speed-option-btn ${playbackSpeed === speed ? 'active' : ''}`}
                          onClick={() => setPlaybackSpeed(speed)}
                        >
                          {speed}x
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                {timeline && (
                  <div className="scrubber-bar">
                    <span className="timer">{currentTick ? currentTick.timestamp : '00:00'}</span>
                    <input
                      type="range"
                      min="0"
                      max={timeline.length - 1}
                      value={currentTickIndex}
                      onChange={(e) => {
                        setIsPlaying(false)
                        setCurrentTickIndex(parseInt(e.target.value))
                      }}
                      className="slider-input"
                    />
                    <span className="timer total">{timeline[timeline.length - 1].timestamp}</span>
                  </div>
                )}
              </div>

              {simulationError && (
                <div className="error-panel">
                  Error loading timeline data: {simulationError}
                </div>
              )}

              {timeline ? (
                <div className="simulation-data-container">
                  {/* Spotlight Candidate Card */}
                  {currentResults && currentResults.candidate && (
                    <div className="panel spotlight-card">
                      <div className="spotlight-header">
                        <div>
                          <span className="spotlight-title">Candidate Highlight</span>
                          <h2 className="candidate-name">{currentResults.candidate.display_name}</h2>
                        </div>
                        {currentResults.ambiguous ? (
                          <span className="badge amber">AMBIGUOUS STATUS</span>
                        ) : (
                          <span className="badge emerald">VERIFIED MATCH</span>
                        )}
                      </div>

                      <div className="spotlight-body">
                        {renderConfidenceGauge(currentResults.candidate.confidence)}

                        <div className="spotlight-meta">
                          <div className="meta-item">
                            <span className="label">Participant ID</span>
                            <span className="val">{currentResults.candidate.participant_id}</span>
                          </div>
                          <div className="meta-item">
                            <span className="label">Aggregate Score</span>
                            <span className="val">{currentResults.candidate.total_score.toFixed(1)} / {currentResults.candidate.max_score}</span>
                          </div>
                          {currentTick && currentTick.active_screen_sharer === currentResults.candidate.participant_id && (
                            <div className="screen-share-badge">
                              Screen Sharing Active
                            </div>
                          )}
                        </div>
                      </div>

                      {currentResults.ambiguous && (
                        <div className="ambiguity-notice">
                          Margin between top candidate and next participant is less than 5%. Candidate is currently ambiguous.
                        </div>
                      )}

                      {/* Signals breakdown */}
                      <div className="spotlight-signals-breakdown">
                        <h3>Weak-Signal Contribution breakdown</h3>
                        <div className="signals-rows">
                          {currentResults.candidate.signals.map((sig, idx) => (
                            <div key={idx} className="sig-item-row">
                              <div className="sig-row-top">
                                <span className="sig-name">{sig.signal}</span>
                                <span className="sig-score">{sig.score.toFixed(1)} / {sig.max_score}</span>
                              </div>
                              <div className="sig-row-bar">
                                <div 
                                  className="sig-row-fill" 
                                  style={{ 
                                    width: `${(sig.score / sig.max_score) * 100}%`,
                                    backgroundColor: PARTICIPANT_COLORS[currentResults.candidate.participant_id]
                                  }}
                                ></div>
                              </div>
                              <div className="sig-row-desc">{sig.reason}</div>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Real-time Confidence chart */}
                  <div className="panel chart-panel">
                    <div className="panel-header">
                      <h3>Confidence Score Timeline</h3>
                      <div className="chart-legend">
                        {currentResults && currentResults.ranking.map(p => (
                          <div key={p.participant_id} className="legend-item">
                            <span className="color-dot" style={{ backgroundColor: PARTICIPANT_COLORS[p.participant_id] }}></span>
                            <span>{p.display_name} ({p.confidence.toFixed(0)}%)</span>
                          </div>
                        ))}
                      </div>
                    </div>
                    <div className="chart-container">
                      {renderConfidenceChart()}
                    </div>
                  </div>

                  {/* Participant rankings */}
                  {currentResults && (
                    <div className="panel rankings-panel">
                      <div className="panel-header">
                        <h3>Ranked Participants</h3>
                      </div>
                      <div className="rank-cards-grid">
                        {currentResults.ranking.map((part, idx) => (
                          <div 
                            key={part.participant_id} 
                            className={`rank-item-card ${idx === 0 ? 'top' : ''}`}
                            style={{ borderLeftColor: PARTICIPANT_COLORS[part.participant_id] }}
                          >
                            <div className="rank-item-header">
                              <span className="rank-badge">#{idx + 1}</span>
                              <span className="rank-name">{part.display_name}</span>
                              <span className="rank-confidence">{part.confidence.toFixed(1)}%</span>
                            </div>
                            <div className="rank-item-details">
                              Score: {part.total_score.toFixed(1)} / {part.max_score}
                            </div>
                            <div className="rank-item-signals">
                              {part.signals.map((sig, sidx) => (
                                <span key={sidx} className={`rank-pill ${sig.score > 0 ? 'active' : ''}`}>
                                  {sig.signal}: {sig.score.toFixed(0)}
                                </span>
                              ))}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                </div>
              ) : (
                <div className="panel placeholder-panel">
                  Click play above to run the live simulation timeline.
                </div>
              )}
            </div>

            {/* Right Column: Monolithic chronological Event Log (no emojis) */}
            <div className="dashboard-column-right">
              <div className="panel log-panel">
                <div className="panel-header">
                  <h3>Chronological Event Log</h3>
                  <span className="log-count">{currentEvents.length} Events</span>
                </div>
                <div className="log-list-container" ref={eventFeedRef}>
                  {currentEvents.length === 0 ? (
                    <div className="log-empty">Waiting for simulation events...</div>
                  ) : (
                    currentEvents.map((evt) => {
                      const color = PARTICIPANT_COLORS[evt.participant_id] || '#9ca3af'
                      return (
                        <div key={evt.tick_index} className={`log-item-row ${evt.event_type}`}>
                          <div className="log-time">[{evt.timestamp}]</div>
                          <div className="log-content">
                            <span className="log-badge">{evt.event_type.replace('_', ' ')}</span>
                            <div className="log-desc">
                              {evt.event_type === 'TRANSCRIPT_ARRIVED' ? (
                                <span>
                                  <strong style={{ color }}>{evt.display_name}</strong>: "{evt.description.split(': "')[1].slice(0, -1)}"
                                </span>
                              ) : (
                                <span>{evt.description}</span>
                              )}
                            </div>
                          </div>
                        </div>
                      )
                    })
                  )}
                </div>
              </div>
            </div>

          </div>
        )}

        {/* SNAPSHOT MODE VIEW */}
        {mode === 'snapshot' && (
          <div className="dashboard-snapshot-view">
            <div className="panel snapshot-controls-card">
              <div className="panel-header">
                <h3>Static Snapshot Analysis</h3>
              </div>
              <p className="panel-description">
                Processes all signal feeds simultaneously at the final tick of the interview timeline.
              </p>
              <button 
                className="btn-primary" 
                onClick={handleIdentifySnapshot} 
                disabled={snapshotLoading}
              >
                {snapshotLoading ? 'Calculating...' : 'Compute Snapshot Results'}
              </button>
            </div>

            {snapshotError && (
              <div className="error-panel">
                {snapshotError}
              </div>
            )}

            {snapshotResults && (
              <div className="snapshot-results-container">
                <div className="panel candidate-hero-snapshot">
                  <div className="hero-snapshot-header">
                    <div>
                      <span className="hero-snapshot-label">Verified Candidate</span>
                      <h2>{snapshotResults.candidate.display_name}</h2>
                    </div>
                    <div className="hero-snapshot-confidence">
                      {snapshotResults.candidate.confidence.toFixed(1)}% Confidence
                    </div>
                  </div>
                  <div className="hero-snapshot-details">
                    <div className="meta-box">
                      <span className="label">Participant ID</span>
                      <span className="value">{snapshotResults.candidate.participant_id}</span>
                    </div>
                    <div className="meta-box">
                      <span className="label">Aggregate Score</span>
                      <span className="value">{snapshotResults.candidate.total_score.toFixed(1)} / {snapshotResults.candidate.max_score}</span>
                    </div>
                  </div>

                  <div className="snapshot-signals-breakdown">
                    <h3>Active Signal Contribution Breakdown</h3>
                    <div className="snapshot-signals-list">
                      {snapshotResults.candidate.signals.map((sig, idx) => (
                        <div key={idx} className="snapshot-sig-card">
                          <div className="sig-header">
                            <span className="name">{sig.signal}</span>
                            <span className="score">{sig.score.toFixed(1)} / {sig.max_score}</span>
                          </div>
                          <div className="sig-desc">
                            {sig.reason}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="panel rankings-panel">
                  <div className="panel-header">
                    <h3>Ranked Participant List</h3>
                  </div>
                  <div className="rank-cards-grid">
                    {snapshotResults.ranking.map((part, idx) => (
                      <div 
                        key={part.participant_id} 
                        className={`rank-item-card ${idx === 0 ? 'top' : ''}`}
                        style={{ borderLeftColor: PARTICIPANT_COLORS[part.participant_id] }}
                      >
                        <div className="rank-item-header">
                          <span className="rank-badge">#{idx + 1}</span>
                          <span className="rank-name">{part.display_name}</span>
                          <span className="rank-confidence">{part.confidence.toFixed(1)}%</span>
                        </div>
                        <div className="rank-item-details">
                          Score: {part.total_score.toFixed(1)} / {part.max_score}
                        </div>
                        <div className="rank-item-signals">
                          {part.signals.map((sig, sidx) => (
                            <span key={sidx} className={`rank-pill ${sig.score > 0 ? 'active' : ''}`}>
                              {sig.signal}: {sig.score.toFixed(0)}
                            </span>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                  {snapshotResults.ambiguous && (
                    <div className="ambiguity-notice">
                      Warning: Multiple participants have close matching scores. Candidate state is ambiguous.
                    </div>
                  )}
                </div>
              </div>
            )}

            {!snapshotResults && !snapshotLoading && (
              <div className="panel placeholder-panel">
                Select a scenario above and click Compute Snapshot Results to view candidate analysis.
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  )
}

export default App
