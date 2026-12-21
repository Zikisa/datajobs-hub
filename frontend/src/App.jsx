
import { useEffect, useState } from 'react'
import './App.css'

const API_URL = 'http://localhost:8000'

function formatDate(dateString) {
  if (!dateString) return 'Not specified'

  const date = new Date(dateString)

  if (Number.isNaN(date.getTime())) {
    return 'Not specified'
  }

  return new Intl.DateTimeFormat('en-ZA', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    timeZone: 'UTC'
  }).format(date)
}

function App() {
  const [jobs, setJobs] = useState([])
  const [search, setSearch] = useState('')
  const [location, setLocation] = useState('')
  const [category, setCategory] = useState('')

  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(10)
  const [total, setTotal] = useState(0)
  const [totalPages, setTotalPages] = useState(0)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const [detailViewOpen, setDetailViewOpen] = useState(false)
  const [detailJob, setDetailJob] = useState(null)
  const [detailLoading, setDetailLoading] = useState(false)
  const [detailError, setDetailError] = useState('')
  const [shareMessage, setShareMessage] = useState('')

  async function fetchJobs(
    filters = {},
    requestedPage = 1,
    requestedPageSize = pageSize
  ) {
    setLoading(true)
    setError('')

    try {
      const params = new URLSearchParams()

      if (filters.q) params.append('q', filters.q)
      if (filters.location) params.append('location', filters.location)
      if (filters.category) params.append('category', filters.category)

      params.append('page', requestedPage)
      params.append('page_size', requestedPageSize)

      const response = await fetch(
        `${API_URL}/api/jobs?${params.toString()}`
      )

      if (!response.ok) {
        throw new Error('Unable to retrieve job listings.')
      }

      const data = await response.json()

      setJobs(data.jobs)
      setTotal(data.total)
      setPage(data.page)
      setTotalPages(data.total_pages)
    } catch (err) {
      setError(
        'Could not connect to DataJobs Hub. Please check that the backend is running.'
      )
      setJobs([])
      setTotal(0)
      setTotalPages(0)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
  function handlePopState() {
    const params = new URLSearchParams(window.location.search)
    const jobId = params.get('job')

    if (jobId && /^\d+$/.test(jobId)) {
      openJobDetails(Number(jobId), false)
    } else {
      setDetailViewOpen(false)
      setDetailJob(null)
      setDetailError('')
      setDetailLoading(false)
    }
  }

  handlePopState()

  window.addEventListener('popstate', handlePopState)

  return () => {
    window.removeEventListener('popstate', handlePopState)
  }
}, [])

   useEffect(() => {
    if (detailJob) {
      document.title = `${detailJob.title} at ${detailJob.company} | DataJobs Hub`
    } else {
      document.title = 'DataJobs Hub | South Africa Data Careers'
    }
  }, [detailJob])

  function getCurrentFilters() {
    return {
      q: search.trim(),
      location,
      category
    }
  }

  function handleSearch(event) {
    event.preventDefault()
    setPage(1)
    fetchJobs(getCurrentFilters(), 1)
  }

  function clearFilters() {
    setSearch('')
    setLocation('')
    setCategory('')
    setPage(1)
    fetchJobs({}, 1)
  }

  function handlePageChange(newPage) {
    if (newPage < 1 || newPage > totalPages) return

    setPage(newPage)
    fetchJobs(getCurrentFilters(), newPage)
  }

  function handlePageSizeChange(event) {
    const newSize = Number(event.target.value)

    setPageSize(newSize)
    setPage(1)
    fetchJobs(getCurrentFilters(), 1, newSize)
  }

  function handleCategorySelect(selectedCategory) {
    setCategory(selectedCategory)
    setSearch('')
    setLocation('')
    setPage(1)

    fetchJobs({ category: selectedCategory }, 1)

    document.getElementById('jobs')?.scrollIntoView({
      behavior: 'smooth'
    })
  }

  
async function openJobDetails(jobId, updateUrl = true) {
  if (updateUrl) {
  window.history.pushState(
    { dataJobsHubJob: true },
    '',
    `/?job=${jobId}`
  )
}

  setDetailViewOpen(true)
  setDetailJob(null)
  setDetailError('')
  setDetailLoading(true)

  document.getElementById('home')?.scrollIntoView({
    behavior: 'smooth'
  })

  try {
    const response = await fetch(`${API_URL}/api/jobs/${jobId}`)

    if (!response.ok) {
      throw new Error('Unable to retrieve this job.')
    }

    const data = await response.json()
    setDetailJob(data)
  } catch (err) {
    setDetailError(
      'Could not load this job. Please check your connection and try again.'
    )
  } finally {
    setDetailLoading(false)
  }
}


  
function closeJobDetails() {
  const url = new URL(window.location.href)

  if (window.history.state?.dataJobsHubJob) {
    window.history.back()
    return
  }

  url.searchParams.delete('job')

  window.history.replaceState(
    {},
    '',
    `${url.pathname}${url.search}${url.hash}`
  )

  setDetailViewOpen(false)
  setDetailJob(null)
  setDetailError('')
  setDetailLoading(false)
  setShareMessage('')
}


  function isValidApplyUrl(url) {
    if (!url) return false

    try {
      return new URL(url).protocol === 'https:'
    } catch {
      return false
    }
  }

  return (
    <div className="app">
      <header className="navbar">
        <a
          href="#home"
          className="logo"
          onClick={closeJobDetails}
        >
          DataJobs<span>Hub</span>
        </a>

        <nav>
          <a href="#home" onClick={closeJobDetails}>Home</a>
          <a href="#jobs" onClick={closeJobDetails}>Find Jobs</a>
          <a href="#categories" onClick={closeJobDetails}>Categories</a>
          <a href="#about">About</a>
        </nav>

        <a
          href="#jobs"
          className="get-started"
          onClick={closeJobDetails}
        >
          Find Opportunities
        </a>
      </header>

      <main>
        {detailViewOpen ? (
          <section className="job-detail-page">
            <button
              className="back-button"
              onClick={closeJobDetails}
            >
              ← Back to job listings
            </button>

            {detailLoading && (
              <p className="status-message">
                Loading job details...
              </p>
            )}

            {detailError && (
              <div className="error-message">
                <p>{detailError}</p>
                <button onClick={closeJobDetails}>
                  Return to job listings
                </button>
              </div>
            )}

            {detailJob && (
              <article className="job-detail-card">
                <span className="job-category">
                  {detailJob.category}
                </span>

                <h1>{detailJob.title}</h1>

                <p className="detail-company">
                  {detailJob.company}
                </p>

                <div className="detail-meta">
                  <span>Location: {detailJob.location}</span>
                  <span>Work mode: {detailJob.work_mode}</span>
                  <span>
                    Employment: {detailJob.employment_type}
                  </span>
                </div>

                <div className="detail-divider" />

                <h2>Job description</h2>
                <p className="detail-description">
                  {detailJob.description ||
                    'No description was provided by the original source.'}
                </p>

                <h2>Skills</h2>

                {detailJob.skills?.length > 0 ? (
                  <div className="skills">
                    {detailJob.skills.map((skill) => (
                      <span key={skill}>{skill}</span>
                    ))}
                  </div>
                ) : (
                  <p className="detail-muted">
                    No specific skills were listed.
                  </p>
                )}

                <div className="detail-divider" />

                <div className="detail-source">
                  <p>
                    Listing source: <strong>{detailJob.source}</strong>
                  </p>

                  {detailJob.date_posted && (
                    <p>
                      Date posted:{' '}
                      {formatDate(detailJob.date_posted)}
                    </p>
                  )}
                </div>

                {isValidApplyUrl(detailJob.source_url) ? (
                  <>
                    <a
                      className="apply-button"
                      href={detailJob.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      Apply on {detailJob.source} ↗
                    </a>
                    <button
                      className="share-button"
                      onClick={() => {
                        const jobUrl = `${window.location.origin}/?job=${detailJob.id}`

                        navigator.clipboard.writeText(jobUrl)
                          .then(() => {
                            setShareMessage('Job link copied!')
                          })
                          .catch(() => {
                            setShareMessage('Unable to copy the job link.')
                         })
                      }}
                    > 
                      Share Job ↗
                    </button>

                    {shareMessage && (
                      <p className="share-message">
                        {shareMessage}
                      </p>
      )}
                  </>
                ) : (
                  <p className="detail-muted">
                    An external application link is not available for this listing.
                  </p>
                )}
              </article>
            )}
          </section>
        ) : (
          <>
            <section className="hero" id="home">
              <div className="hero-content">
                <span className="eyebrow">
                  SOUTH AFRICA'S DATA CAREER PLATFORM
                </span>

                <h1>
                  Find your next
                  <br />
                  <span>data opportunity.</span>
                </h1>

                <p className="hero-description">
                  Discover Data Analyst, Data Engineer, Business
                  Intelligence and Data Science opportunities
                  from multiple job sources in one place.
                </p>

                <form className="search-box" onSubmit={handleSearch}>
                  <input
                    type="text"
                    placeholder="Search job titles, skills or companies..."
                    value={search}
                    onChange={(event) => setSearch(event.target.value)}
                  />

                  <select
                    value={location}
                    onChange={(event) => setLocation(event.target.value)}
                  >
                    <option value="">All locations</option>
                    <option value="Cape Town">Cape Town</option>
                    <option value="Johannesburg">Johannesburg</option>
                    <option value="Pretoria">Pretoria</option>
                    <option value="Durban">Durban</option>
                    <option value="Remote - South Africa">
                      Remote - South Africa
                    </option>
                  </select>

                  <button type="submit">Search Jobs</button>
                </form>

                <p className="popular-searches">
                  Popular: Python · SQL · Power BI · Data Engineering
                </p>
              </div>
            </section>

            <section className="stats">
              <div>
                <h2>South Africa</h2>
                <p>Our primary job market</p>
              </div>

              <div>
                <h2>10+</h2>
                <p>Data career categories</p>
              </div>

              <div>
                <h2>Live API</h2>
                <p>Connected job search</p>
              </div>
            </section>

            <section className="categories" id="categories">
              <div className="section-heading">
                <span>EXPLORE OPPORTUNITIES</span>
                <h2>Find your place in the data world</h2>
                <p>
                  Explore roles that match your skills and career goals.
                </p>
              </div>

              <div className="category-grid">
                <button
                  className="category-card"
                  onClick={() => handleCategorySelect('Data Analytics')}
                >
                  <div className="category-icon">📊</div>
                  <h3>Data Analytics</h3>
                  <p>
                    Data Analyst, Junior Data Analyst and Reporting Analyst roles.
                  </p>
                </button>

                <button
                  className="category-card"
                  onClick={() => handleCategorySelect('Data Engineering')}
                >
                  <div className="category-icon">⚙️</div>
                  <h3>Data Engineering</h3>
                  <p>
                    Data Engineer, ETL Developer and Analytics Engineer roles.
                  </p>
                </button>

                <button
                  className="category-card"
                  onClick={() => handleCategorySelect('Business Intelligence')}
                >
                  <div className="category-icon">📈</div>
                  <h3>Business Intelligence</h3>
                  <p>
                    Power BI Developer, BI Analyst and Reporting roles.
                  </p>
                </button>

                <button
                  className="category-card"
                  onClick={() => handleCategorySelect('Data Science')}
                >
                  <div className="category-icon">🤖</div>
                  <h3>Data Science</h3>
                  <p>
                    Data Scientist and Machine Learning opportunities.
                  </p>
                </button>
              </div>
            </section>

            <section className="jobs-section" id="jobs">
              <div className="jobs-heading">
                <div>
                  <span className="section-label">JOB BOARD</span>
                  <h2>Latest opportunities</h2>
                  <p>
                    Explore the listings currently available in our system.
                  </p>
                </div>

                <button className="clear-button" onClick={clearFilters}>
                  Clear filters
                </button>
              </div>

              {loading && (
                <p className="status-message">Loading jobs...</p>
              )}

              {error && (
                <p className="error-message">{error}</p>
              )}

              {!loading && !error && (
                <>
                  <p className="job-count">
                    {total} job{total === 1 ? '' : 's'} found
                  </p>

                  {jobs.length > 0 ? (
                    <>
                      <div className="job-list">
                        {jobs.map((job) => (
                          <article className="job-card" key={job.id}>
                            <div className="job-card-top">
                              <div>
                                <span className="job-category">
                                  {job.category}
                                </span>
                                <h3>{job.title}</h3>
                                <p className="company-name">
                                  {job.company}
                                </p>
                              </div>

                              <span className="employment-type">
                                {job.employment_type}
                              </span>
                            </div>

                            <div className="job-details">
                              <span>📍 {job.location}</span>
                              <span>💼 {job.work_mode}</span>
                            </div>

                            <div className="skills">
                              {job.skills?.map((skill) => (
                                <span key={skill}>{skill}</span>
                              ))}
                            </div>

                            <p className="job-source">
                              Source: {job.source}
                            </p>

                            <button
                              className="view-details-button"
                              onClick={() => openJobDetails(job.id)}
                            >
                              View Details →
                            </button>
                          </article>
                        ))}
                      </div>

                      {totalPages > 0 && (
                        <div className="pagination">
                          <div className="pagination-info">
                            Showing {((page - 1) * pageSize) + 1}–
                            {Math.min(page * pageSize, total)} of {total} jobs
                          </div>

                          <div className="pagination-controls">
                            <button
                              onClick={() => handlePageChange(page - 1)}
                              disabled={page === 1 || loading}
                            >
                              Previous
                            </button>

                            <span>
                              Page {page} of {totalPages}
                            </span>

                            <button
                              onClick={() => handlePageChange(page + 1)}
                              disabled={page === totalPages || loading}
                            >
                              Next
                            </button>
                          </div>

                          <label className="page-size-control">
                            Jobs per page
                            <select
                              value={pageSize}
                              onChange={handlePageSizeChange}
                            >
                              <option value="2">2</option>
                              <option value="5">5</option>
                              <option value="10">10</option>
                              <option value="20">20</option>
                              <option value="50">50</option>
                            </select>
                          </label>
                        </div>
                      )}
                    </>
                  ) : (
                    <div className="empty-state">
                      <h3>No matching jobs found</h3>
                      <p>
                        Try changing your search terms or location.
                      </p>
                      <button onClick={clearFilters}>
                        View all jobs
                      </button>
                    </div>
                  )}
                </>
              )}
            </section>

            <section className="cta">
              <h2>Your next data career starts here.</h2>
              <p>Explore opportunities across South Africa.</p>
              <a href="#jobs">Explore Jobs</a>
            </section>
          </>
        )}
      </main>

      <footer id="about">
        <div className="logo">
          DataJobs<span>Hub</span>
        </div>
        <p>
          Connecting South Africa's data talent with opportunity.
        </p>
        <small>© 2026 DataJobs Hub. All rights reserved.</small>
      </footer>
    </div>
  )
}

export default App
