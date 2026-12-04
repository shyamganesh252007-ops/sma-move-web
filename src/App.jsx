import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { AnimatePresence, motion, useReducedMotion } from 'framer-motion'
import {
  Activity, ArrowDown, ArrowRight, ArrowUpRight, CalendarDays, Check, CheckCircle2,
  ChevronRight, Circle, ClipboardCheck, ClipboardList, FileText, Heart, HeartHandshake,
  LockKeyhole, Menu, MoveUpRight, ShieldCheck, Sparkles, Stethoscope, Users, X,
} from 'lucide-react'
import { api, endpoints, tokenStore } from './services/api'

const roleOptions = [
  { id: 'patient', label: 'Patient', icon: Heart, caption: 'My care and wellbeing' },
  { id: 'caregiver', label: 'Family / caregiver', icon: Users, caption: 'Care shared with me' },
  { id: 'professional', label: 'Healthcare professional', icon: Stethoscope, caption: 'Clinical workspace' },
]
const nav = [
  ['dashboard', 'Overview', Activity], ['care-plan', 'Daily care plan', ClipboardList],
  ['appointments', 'Appointments', CalendarDays], ['wellbeing', 'Wellbeing', Heart],
  ['move-track', 'MoveTrack', MoveUpRight], ['records', 'Medical records', FileText],
  ['connected-care', 'Connected care', Users],
]
const today = () => new Date().toLocaleDateString('en-CA')
const roleLabel = role => roleOptions.find(item => item.id === role)?.label || 'SMA-Move member'
const valueOf = (object, ...keys) => keys.map(key => object?.[key]).find(value => value !== undefined && value !== null && value !== '')
const listOf = (data, ...keys) => keys.map(key => data?.[key]).find(Array.isArray) || (Array.isArray(data) ? data : [])

export default function App() {
  const location = useLocation()
  const navigate = useNavigate()
  const [user, setUser] = useState(null)
  const [restoring, setRestoring] = useState(Boolean(tokenStore.get()))
  const [mobileNav, setMobileNav] = useState(false)
  const path = location.pathname.replace(/^\/+|\/+$/g, '')

  useEffect(() => {
    if (!tokenStore.get()) return
    let alive = true
    api(endpoints.me).then(data => {
      if (alive) setUser(data?.user || data)
    }).catch(() => tokenStore.clear()).finally(() => alive && setRestoring(false))
    return () => { alive = false }
  }, [])

  const signOut = async () => {
    try { await api(endpoints.logout, { method: 'POST' }) } catch { /* Clear the local session even if the network is unavailable. */ }
    tokenStore.clear()
    setUser(null)
    navigate('/')
  }

  if (restoring) return <div className="boot-screen"><div className="brand-mark"><Activity /></div><span>Restoring your secure session…</span></div>
  if (!user) {
    if (path === 'signin' || path === 'register' || path === 'forgot-password' || path === 'reset-password') {
      return <AuthPage initialMode={path === 'register' ? 'signup' : path === 'forgot-password' ? 'forgot' : path === 'reset-password' ? 'reset' : 'signin'} onSignedIn={nextUser => { setUser(nextUser); navigate('/dashboard') }} />
    }
    return <Landing />
  }
  return <Workspace user={user} page={path || 'dashboard'} mobileNav={mobileNav} setMobileNav={setMobileNav} signOut={signOut} />
}

function Brand({ light = false }) {
  return <Link to="/" className={`brand-lockup ${light ? 'brand-light' : ''}`} aria-label="SMA-Move home">
    <span className="brand-mark"><Activity size={20} strokeWidth={2.4} /></span>
    <span><b>SMA-Move</b><small>Care that moves with you</small></span>
  </Link>
}

function Landing() {
  const reduceMotion = useReducedMotion()
  const [menu, setMenu] = useState(false)
  const reveal = { initial: { opacity: 0, y: reduceMotion ? 0 : 22 }, whileInView: { opacity: 1, y: 0 }, viewport: { once: true, amount: .16 }, transition: { duration: reduceMotion ? 0 : .55 } }
  return <div className="landing">
    <header className="site-header">
      <div className="site-header-inner"><Brand />
        <button className="mobile-menu-trigger" onClick={() => setMenu(v => !v)} aria-label={menu ? 'Close menu' : 'Open menu'}>{menu ? <X /> : <Menu />}</button>
        <nav className={`site-nav ${menu ? 'site-nav-open' : ''}`} aria-label="Main navigation">
          <a href="#care">Care, connected</a><a href="#how">How it works</a><a href="#privacy">Privacy</a>
          <Link className="nav-signin" to="/signin">Sign in</Link><Link className="button button-small" to="/register">Get started <ArrowRight size={16} /></Link>
        </nav>
      </div>
    </header>
    <main>
      <section className="hero-section">
        <div className="hero-copy">
          <motion.div className="eyebrow-pill" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}><span className="live-dot" /> SUPPORT FOR THE SMA COMMUNITY</motion.div>
          <motion.h1 initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: .08, duration: .6 }}>Every movement matters.<br /><em>Every moment deserves care.</em></motion.h1>
          <motion.p className="hero-lede" initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: .2 }}>A connected care companion that brings daily routines, trusted people and healthcare professionals into one supportive space.</motion.p>
          <motion.div className="hero-actions" initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: .28 }}><Link className="button" to="/register">Get started <ArrowUpRight size={17} /></Link><Link className="button button-outline" to="/signin">Sign in <ArrowRight size={16} /></Link></motion.div>
          <motion.div className="hero-trust" initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: .38 }}><span><ShieldCheck size={16} /> Your choices come first</span><i /> <span>Made for life with SMA</span></motion.div>
        </div>
        <div className="hero-art" aria-label="Illustration of a connected care overview">
          <div className="art-glow" /><div className="art-orbit orbit-one" /><div className="art-orbit orbit-two" />
          <motion.div className="care-card main-care-card" animate={reduceMotion ? {} : { y: [0, -7, 0] }} transition={{ duration: 5.5, repeat: Infinity, ease: 'easeInOut' }}>
            <div className="care-card-top"><span className="mini-brand"><Activity size={15} /> SMA-Move</span><span className="today-tag">TODAY</span></div>
            <div className="care-greeting"><small>A LITTLE AT A TIME</small><b>Your care, your pace.</b><span>Here’s space for what matters today.</span></div>
            <div className="care-card-divider" />
            <div className="care-card-label"><span>Daily care plan</span><b>2 of 3</b></div><div className="care-progress-line"><i /></div>
            <div className="mini-task done"><span><Check size={13} /></span><b>Morning routine</b><small>Done</small></div>
            <div className="mini-task"><span><Circle size={13} /></span><b>Wellbeing check-in</b><small>Whenever you're ready</small></div>
            <div className="care-card-foot"><span className="avatar-stack"><i>A</i><i>M</i><i>+</i></span><span>Your circle, when you need them</span><ChevronRight size={15} /></div>
          </motion.div>
          <motion.div className="float-note note-heart" animate={reduceMotion ? {} : { y: [0, -6, 0], rotate: [0, 2, 0] }} transition={{ duration: 4.6, repeat: Infinity }}><span><Heart size={18} /></span><div><b>Care that connects</b><small>People you choose</small></div></motion.div>
          <motion.div className="float-note note-shield" animate={reduceMotion ? {} : { y: [0, 6, 0] }} transition={{ duration: 5.2, repeat: Infinity }}><ShieldCheck size={17} /><span>Your privacy stays yours</span></motion.div>
          <div className="art-spark spark-a">✳</div><div className="art-spark spark-b">✧</div>
        </div>
        <a className="scroll-cue" href="#care"><ArrowDown size={15} /> Explore SMA-Move</a>
      </section>
      <section className="intro-strip" id="care"><div><span className="eyebrow">A SUPPORTIVE SPACE, BUILT AROUND YOU</span><h2>Care feels better<br />when it moves <em>together.</em></h2></div><p>Living with SMA comes with a lot to coordinate. SMA-Move helps bring everyday care, personal reflections and the people you trust into one calmer view.</p></section>
      <section className="role-section"><motion.div {...reveal} className="section-intro"><span className="eyebrow">THREE PERSPECTIVES. ONE CARE TEAM.</span><h2>Room for everyone<br />who cares.</h2></motion.div><div className="role-cards">
        {roleOptions.map((role, index) => <motion.article {...reveal} transition={{ ...reveal.transition, delay: index * .08 }} className={`role-feature role-${index}`} key={role.id}><span className="feature-icon"><role.icon size={20} /></span><small>{role.caption}</small><h3>{role.label}</h3><p>{['Keep routines, appointments and personal wellbeing together, with control over what gets shared.', 'Stay informed about the care a patient has chosen to share with you.', 'See patient-shared information within verified, approved clinical relationships.'][index]}</p><Link to="/register">Explore this space <ArrowUpRight size={15} /></Link></motion.article>)}
      </div></section>
      <section className="feature-section" id="how"><motion.div {...reveal} className="section-intro"><span className="eyebrow">SMALL MOMENTS, MORE CONNECTED</span><h2>One place for the<br />whole care journey.</h2><p>Useful tools that meet you where you are, and leave the decisions in your hands.</p></motion.div><div className="feature-grid">
        <motion.article {...reveal} className="feature-tile feature-wide"><div className="tile-illustration tile-routine"><div className="tile-ring"><ClipboardCheck size={28} /><b>Today</b></div><span>Routine, at your pace</span><span>Appointments, in one view</span></div><div><span className="eyebrow">DAY TO DAY</span><h3>Care that fits real life.</h3><p>Keep track of care tasks and appointments in a gentle, flexible space.</p></div></motion.article>
        <motion.article {...reveal} className="feature-tile feature-mint"><span className="tile-icon"><HeartHandshake size={21} /></span><span className="eyebrow">YOUR PEOPLE</span><h3>A circle you choose.</h3><p>Share information with family and professionals on your terms.</p><div className="circle-visual"><i>Y</i><i>F</i><i>+</i><span>Only with your approval</span></div></motion.article>
        <motion.article {...reveal} className="feature-tile feature-blue"><span className="tile-icon"><Activity size={21} /></span><span className="eyebrow">MOVETRACK</span><h3>Movement, thoughtfully.</h3><p>Review available session summaries from your connected SMA-Move experience. The web never starts a camera session.</p><div className="wave-line"><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /></div></motion.article>
      </div></section>
      <section className="privacy-section" id="privacy"><div className="privacy-art"><div className="privacy-orb"><LockKeyhole size={35} /></div><span className="privacy-leaf leaf-a">✳</span><span className="privacy-leaf leaf-b">✧</span></div><motion.div {...reveal}><span className="eyebrow">PRIVATE BY DESIGN</span><h2>Your care is personal.<br /><em>Your choices are, too.</em></h2><p>Access follows your account and the permissions recorded by SMA-Move. Caregiver relationships and clinical sharing are controlled by backend consent and authorization checks.</p><div className="privacy-points"><span><CheckCircle2 size={17} /> Consent-led sharing</span><span><CheckCircle2 size={17} /> Verified professional access</span><span><CheckCircle2 size={17} /> No browser camera sessions</span></div></motion.div></section>
      <section className="closing-section"><div><span className="eyebrow">CARE THAT MOVES WITH YOU</span><h2>Start with what<br />matters to you.</h2><p>Your care journey is your own. SMA-Move is here to help you keep it connected.</p></div><Link className="button button-light" to="/register">Create your account <ArrowUpRight size={17} /></Link><div className="closing-orb" /></section>
      <section className="faq-section"><motion.div {...reveal} className="section-intro"><span className="eyebrow">A FEW THINGS TO KNOW</span><h2>Clear answers,<br />gentle start.</h2></motion.div><div className="faq-list"><details><summary>Who is SMA-Move for?<ChevronRight /></summary><p>People living with SMA, the family members and caregivers they approve, and verified healthcare professionals with an active patient relationship.</p></details><details><summary>Does SMA-Move provide medical advice?<ChevronRight /></summary><p>No. It is a care support and coordination tool, not an emergency service or a replacement for advice from your healthcare team.</p></details><details><summary>Can a caregiver see my information automatically?<ChevronRight /></summary><p>No. The backend requires an approved relationship and the relevant permissions before shared information is available.</p></details><details><summary>Does the website use my camera for MoveTrack?<ChevronRight /></summary><p>No. The web app can show available session records from the shared backend. It does not start camera tracking or upload camera frames.</p></details></div></section>
    </main>
    <footer className="site-footer"><div className="footer-main"><Brand /><p>Care that moves with you.<br />A connected space for life with SMA.</p><div className="footer-links"><a href="#privacy">Privacy & security</a><a href="mailto:support@sma-move.org">Contact</a><a href="#privacy">Accessibility</a></div></div><div className="footer-bottom"><span>© {new Date().getFullYear()} SMA-Move</span><span>Designed around care, choice and connection.</span><span>This service is not for emergencies.</span></div></footer>
  </div>
}

function AuthPage({ initialMode, onSignedIn }) {
  const navigate = useNavigate()
  const [mode, setMode] = useState(initialMode)
  const [role, setRole] = useState('patient')
  const [form, setForm] = useState({ full_name: '', email: '', password: '', reset_token: '' })
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState(null)
  useEffect(() => setMode(initialMode), [initialMode])
  const update = key => event => setForm(current => ({ ...current, [key]: event.target.value }))
  const submit = async event => {
    event.preventDefault(); setBusy(true); setNotice(null)
    try {
      if (mode === 'signin') {
        const data = await api(endpoints.login, { method: 'POST', body: { email: form.email.trim(), password: form.password } })
        const account = data?.user
        const actualRole = account?.role
        if (!data?.access_token || !roleOptions.some(option => option.id === actualRole)) throw new Error('The server response did not include a recognized account and access token.')
        if (actualRole !== role) throw new Error(`This account is registered as ${roleLabel(actualRole)}. Select that account type to continue.`)
        tokenStore.set(data.access_token)
        onSignedIn(account)
      } else if (mode === 'signup') {
        const data = await api(endpoints.signup, { method: 'POST', body: { full_name: form.full_name.trim(), email: form.email.trim(), password: form.password, role } })
        setNotice({ kind: 'success', text: data?.activation_notice || 'Your account request was received. Use the verification steps provided by SMA-Move before signing in.' })
      } else if (mode === 'forgot') {
        const data = await api(endpoints.forgotPassword, { method: 'POST', body: { email: form.email.trim() } })
        setNotice({ kind: 'success', text: data?.message || 'If an account with that email exists, password reset instructions have been generated.' })
      } else {
        await api(endpoints.resetPassword, { method: 'POST', body: { token: form.reset_token.trim(), new_password: form.password } })
        setNotice({ kind: 'success', text: 'Your password has been reset. You can now sign in.' })
        setMode('signin')
        navigate('/signin')
      }
    } catch (error) { setNotice({ kind: 'error', text: error.message }) }
    finally { setBusy(false) }
  }
  const switchMode = next => { setNotice(null); setMode(next); navigate(next === 'signup' ? '/register' : next === 'forgot' ? '/forgot-password' : next === 'reset' ? '/reset-password' : '/signin') }
  return <div className="auth-page"><aside className="auth-story"><Brand light /><div className="auth-story-copy"><span className="eyebrow">CARE, CONNECTION & CONFIDENCE</span><h1>One connected space<br /><em>for your care journey.</em></h1><p>Stay connected to daily care, trusted people and your healthcare team, with your choice and privacy at the centre.</p><div className="auth-story-points"><span><ClipboardList /> Care that fits your day</span><span><Users /> Your trusted circle</span><span><ShieldCheck /> Privacy by design</span></div></div><div className="auth-story-foot"><ShieldCheck size={16} /> Your care information is personal. You decide what to share.</div><div className="auth-story-shape" /></aside>
    <main className="auth-panel"><div className="auth-panel-top"><Link to="/" className="back-home">← Back to SMA-Move</Link><span className="secure-label"><LockKeyhole size={14} /> SECURE ACCOUNT ACCESS</span></div><div className="auth-card"><span className="eyebrow">{mode === 'signin' ? 'WELCOME BACK' : mode === 'signup' ? 'YOUR SPACE STARTS HERE' : 'ACCOUNT RECOVERY'}</span><h2>{mode === 'signin' ? 'Sign in to SMA-Move' : mode === 'signup' ? 'Create your account' : mode === 'reset' ? 'Choose a new password' : 'Reset your password'}</h2><p className="auth-subcopy">{mode === 'signin' ? 'Choose your account type, then sign in securely.' : mode === 'signup' ? 'Pick the account that matches your role in care.' : mode === 'reset' ? 'Enter the reset token from your password recovery instructions.' : 'Enter your email to begin password recovery.'}</p>
      <div className="auth-tabs"><button className={mode === 'signin' ? 'active' : ''} onClick={() => switchMode('signin')}>Sign in</button><button className={mode === 'signup' ? 'active' : ''} onClick={() => switchMode('signup')}>Create account</button></div>
      <div className="auth-role-label">I AM A</div><div className="auth-role-choices">{roleOptions.map(option => <button type="button" key={option.id} className={role === option.id ? 'selected' : ''} onClick={() => setRole(option.id)}><option.icon size={17} /><span>{option.label}</span></button>)}</div>
      <form className="auth-form" onSubmit={submit}>
        {mode === 'signup' && <label>Full name<input autoComplete="name" required minLength={2} value={form.full_name} onChange={update('full_name')} placeholder="Your full name" /></label>}
        {(mode === 'signin' || mode === 'signup' || mode === 'forgot') && <label>Email address<input type="email" autoComplete="email" required value={form.email} onChange={update('email')} placeholder="you@example.com" /></label>}
        {mode === 'reset' && <label>Reset token<input autoComplete="one-time-code" required value={form.reset_token} onChange={update('reset_token')} placeholder="Paste your reset token" /></label>}
        {mode !== 'forgot' && <label>Password<input type="password" autoComplete={mode === 'signin' ? 'current-password' : 'new-password'} required minLength={8} value={form.password} onChange={update('password')} placeholder="Enter your password" /></label>}
        {mode === 'signin' && <button type="button" className="forgot-link" onClick={() => switchMode('forgot')}>Forgot password?</button>}
        {notice && <div className={`form-notice ${notice.kind}`} role={notice.kind === 'error' ? 'alert' : 'status'}>{notice.text}</div>}
        <button className="button auth-submit" disabled={busy}>{busy ? 'Please wait…' : mode === 'signin' ? 'Sign in securely' : mode === 'signup' ? 'Create account' : mode === 'reset' ? 'Reset password' : 'Continue'} {!busy && <ArrowRight size={16} />}</button>
      </form>
      {mode === 'forgot' && <button type="button" className="back-signin" onClick={() => switchMode('reset')}>I have a reset token</button>}
      {(mode === 'forgot' || mode === 'reset') && <button type="button" className="back-signin" onClick={() => switchMode('signin')}>← Back to sign in</button>}
      <p className="auth-note">Professional access requires backend verification. Caregiver access requires the patient's approval. This service is not an emergency service.</p>
    </div><div className="auth-bottom"><span>© {new Date().getFullYear()} SMA-Move</span><span>Privacy-first care support</span></div></main></div>
}

function Workspace({ user, page, mobileNav, setMobileNav, signOut }) {
  const navigate = useNavigate()
  const currentRole = user.role
  const pages = useMemo(() => currentRole === 'patient' ? nav : currentRole === 'caregiver' ? nav.filter(([key]) => ['dashboard', 'care-plan', 'appointments', 'wellbeing', 'move-track'].includes(key)) : nav.filter(([key]) => ['dashboard', 'appointments', 'wellbeing', 'move-track', 'connected-care'].includes(key)), [currentRole])
  const active = pages.find(([key]) => key === page) || pages[0]
  return <div className="workspace"><AnimatePresence>{mobileNav && <motion.button className="workspace-scrim" aria-label="Close navigation" onClick={() => setMobileNav(false)} initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} />}</AnimatePresence>
    <aside className={`workspace-sidebar ${mobileNav ? 'open' : ''}`}><Brand /><div className="workspace-role"><span>YOUR WORKSPACE</span><b>{roleLabel(currentRole)}</b></div><nav className="workspace-nav">{pages.map(([key, label, Icon]) => <button key={key} className={page === key ? 'current' : ''} onClick={() => { navigate(`/${key}`); setMobileNav(false) }}><Icon size={18} />{label}{page === key && <ChevronRight size={15} />}</button>)}</nav><div className="workspace-sidebar-bottom"><div className="sidebar-assurance"><ShieldCheck size={18} /><span><b>Your information is protected</b><small>Access follows your permissions.</small></span></div><div className="account-mini"><span className="account-avatar">{(user.full_name || 'SM').split(/\s+/).map(part => part[0]).slice(0, 2).join('').toUpperCase()}</span><div><b>{user.full_name || user.email}</b><small>{roleLabel(currentRole)}</small></div><button aria-label="Sign out" title="Sign out" onClick={signOut}><ArrowUpRight size={17} /></button></div></div></aside>
    <main className="workspace-main"><header className="workspace-topbar"><button className="workspace-menu" onClick={() => setMobileNav(true)} aria-label="Open navigation"><Menu /></button><span>Workspace <ChevronRight size={14} /> <b>{active[1]}</b></span><button className="session-pill" onClick={signOut}><span /> Secure session <ArrowUpRight size={15} /></button></header><section className="workspace-content"><PageView user={user} page={page} /></section></main>
  </div>
}

function PageView({ user, page }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [refresh, setRefresh] = useState(0)
  const [pendingId, setPendingId] = useState(null)
  const [feedback, setFeedback] = useState('')
  const [note, setNote] = useState('')
  const [mood, setMood] = useState('Okay')
  const [comfort, setComfort] = useState('Comfortable')
  const pageInfo = {
    dashboard: ['A CALMER VIEW OF CARE', 'Welcome, ' + (user.full_name || 'there'), 'Your connected SMA-Move space, guided by the information available to your account.'],
    'care-plan': ['YOUR ROUTINE', 'Daily care plan', 'A flexible view of care tasks recorded in your shared SMA-Move account.'],
    appointments: ['STAY IN THE LOOP', 'Appointments', 'Visits and follow-ups available to your account.'],
    wellbeing: ['A MOMENT FOR YOU', 'Wellbeing journal', 'Patient-reported reflections from your SMA-Move account.'],
    'move-track': ['OPTIONAL MOVEMENT SUPPORT', 'MoveTrack sessions', 'Session summaries recorded in your SMA-Move account. The browser does not use your camera.'],
    records: ['YOUR INFORMATION', 'Medical records', 'Documents returned by the SMA-Move records service.'],
    'connected-care': ['PEOPLE & PERMISSIONS', 'Connected care', 'Your relationship and access status from the SMA-Move backend.'],
  }
  const [eyebrow, title, description] = pageInfo[page] || pageInfo.dashboard
  const endpoint = page === 'dashboard' ? (user.role === 'patient' ? endpoints.dashboard : user.role === 'caregiver' ? endpoints.caregiverPatients : endpoints.professionalPatients) : page === 'care-plan' ? endpoints.careTasks : page === 'appointments' ? endpoints.appointments : page === 'wellbeing' ? endpoints.journal : page === 'move-track' ? endpoints.moveTrack : page === 'records' ? endpoints.documents : user.role === 'caregiver' ? endpoints.caregiverPatients : user.role === 'professional' ? endpoints.professionalPatients : endpoints.professionalStatus

  useEffect(() => {
    const controller = new AbortController()
    setLoading(true); setError(''); setFeedback('')
    const suffix = page === 'care-plan' ? `?date=${today()}` : page === 'move-track' ? '?limit=20' : ''
    api(`${endpoint}${suffix}`, { signal: controller.signal }).then(result => setData(result)).catch(problem => { if (problem.name !== 'AbortError') setError(problem.message) }).finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [endpoint, page, refresh])

  const tasks = page === 'dashboard' && user.role === 'patient' ? (data?.care_plan?.tasks_preview || []) : listOf(data, 'tasks')
  const taskCompleted = task => {
    const value = valueOf(task, 'is_completed', 'completed', 'done')
    return value === true || value === 1 || value === '1' || value === 'true'
  }
  const refreshData = () => setRefresh(value => value + 1)
  const toggle = async task => {
    const id = valueOf(task, 'id', 'task_id')
    if (!id) return
    setPendingId(id); setFeedback('')
    try { await api(endpoints.toggleTask, { method: 'POST', body: { task_id: Number(id), is_completed: !taskCompleted(task), completed_date: today() } }); setFeedback('Care task updated.'); refreshData() }
    catch (problem) { setFeedback(problem.message) }
    finally { setPendingId(null) }
  }
  const submitJournal = async event => {
    event.preventDefault(); setPendingId('journal'); setFeedback('')
    try { await api(endpoints.createJournal, { method: 'POST', body: { mood, comfort_level: comfort, notes: note.trim() } }); setNote(''); setFeedback('Your reflection was saved.'); refreshData() }
    catch (problem) { setFeedback(problem.message) }
    finally { setPendingId(null) }
  }

  const rows = page === 'appointments' ? listOf(data, 'appointments') : page === 'wellbeing' ? listOf(data, 'entries', 'journal_entries') : page === 'move-track' ? listOf(data, 'sessions') : page === 'records' ? listOf(data, 'documents') : listOf(data, 'patients', 'connections')
  return <>
    <div className="page-heading"><div><span className="eyebrow">{eyebrow}</span><h1>{title}</h1><p>{description}</p></div><button className="refresh-button" onClick={refreshData} disabled={loading}><Activity size={16} /> Refresh</button></div>
    {page === 'dashboard' && <div className="workspace-intro-card"><div><span><Sparkles size={15} /> CARE THAT MOVES WITH YOU</span><h2>Your space, <em>your pace.</em></h2><p>The information below comes directly from your connected SMA-Move account.</p></div><div className="intro-decoration"><HeartHandshake size={32} /></div></div>}
    {error && <div className="workspace-error" role="alert"><ShieldCheck size={19} /><div><b>We couldn't load this information.</b><span>{error}</span></div><button onClick={refreshData}>Try again</button></div>}
    {feedback && <div className={`workspace-feedback ${feedback.includes('updated') || feedback.includes('saved') ? 'success' : ''}`} role="status">{feedback}</div>}
    {loading ? <div className="workspace-loading" aria-label="Loading"><i /><i /><i /></div> : !error && <>
      {page === 'dashboard' && user.role !== 'patient' && <section className="data-panel"><div className="data-panel-head"><div><h2>{user.role === 'caregiver' ? 'Connected patients' : 'Authorized patient roster'}</h2><p>Relationships returned by your SMA-Move account.</p></div><Users size={20} /></div>{listOf(data, 'patients').length ? <div className="data-list">{listOf(data, 'patients').map((person, index) => <article className="record-row" key={valueOf(person, 'patient_user_id', 'id') || index}><span className="record-icon"><Users size={17} /></span><div><b>{valueOf(person, 'patient_name', 'full_name', 'name') || 'Connected patient'}</b><span>{valueOf(person, 'access_status', 'status', 'relationship_status') || 'Connection status provided by SMA-Move'}</span></div><small>{valueOf(person, 'permissions_summary') || ''}</small></article>)}</div> : <EmptyState title="No connections available" detail="Approved patient relationships from your account will appear here." />}</section>}
      {(page === 'dashboard' && user.role === 'patient' || page === 'care-plan') && <>
        {page === 'dashboard' && <div className="dashboard-metrics"><div><span>Next appointment</span><b>{valueOf(data?.next_appointment, 'appointment_date', 'scheduled_at') ? new Date(valueOf(data.next_appointment, 'appointment_date', 'scheduled_at')).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' }) : 'None scheduled'}</b><small>{valueOf(data?.next_appointment, 'title', 'appointment_type') || 'No upcoming visit found'}</small></div><div><span>Wellbeing</span><b>{data?.wellbeing?.has_checked_in_today ? 'Checked in' : 'Not yet'}</b><small>Patient-reported information</small></div><div><span>MoveTrack</span><b>{valueOf(data?.movetrack, 'total_sessions_completed') ?? '—'}</b><small>Sessions recorded</small></div></div>}
        <div className="data-summary"><div><span>Today's tasks</span><b>{page === 'dashboard' ? (data?.care_plan?.completed_tasks ?? tasks.filter(taskCompleted).length) : tasks.filter(taskCompleted).length} <small>of {page === 'dashboard' ? (data?.care_plan?.total_tasks ?? tasks.length) : tasks.length} completed</small></b></div><div className="summary-progress"><span style={{ width: `${page === 'dashboard' ? (data?.care_plan?.progress_percent ?? 0) : tasks.length ? tasks.filter(taskCompleted).length / tasks.length * 100 : 0}%` }} /></div><span className="summary-date"><CalendarDays size={15} />{new Date(`${today()}T12:00:00`).toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long' })}</span></div>
        <section className="data-panel"><div className="data-panel-head"><div><h2>Care plan</h2><p>Today’s tasks from the SMA-Move backend.</p></div><ClipboardCheck size={20} /></div>
          {tasks.length ? <div className="data-list">{tasks.map((task, index) => { const id = valueOf(task, 'id', 'task_id') ?? index; const done = taskCompleted(task); return <article className="data-row" key={id}><button className={`task-toggle ${done ? 'checked' : ''}`} disabled={pendingId === id || user.role === 'professional'} aria-label={done ? 'Mark task incomplete' : 'Mark task complete'} onClick={() => toggle(task)}>{done ? <CheckCircle2 size={20} /> : <Circle size={20} />}</button><div><b>{valueOf(task, 'title', 'task_name') || 'Care task'}</b><span>{valueOf(task, 'description', 'details') || 'No additional details provided.'}</span></div><small>{valueOf(task, 'scheduled_time', 'time', 'category') || (done ? 'Completed' : 'Scheduled')}</small></article> })}</div> : <EmptyState title="No tasks for this date" detail="Your care plan will appear here when tasks are available in your account." />}
        </section>
        <p className="clinical-note"><ShieldCheck size={16} /> This plan is a support tool. Follow guidance from your healthcare team.</p>
      </>}
      {page === 'wellbeing' && user.role === 'patient' && <form className="journal-form" onSubmit={submitJournal}><label>How are you feeling?</label><div className="choice-row">{['Great', 'Good', 'Okay', 'Low', 'Tough'].map(option => <button type="button" key={option} className={mood === option ? 'chosen' : ''} onClick={() => setMood(option)}>{option}</button>)}</div><label>How comfortable do you feel?</label><div className="choice-row">{['Comfortable', 'Somewhat comfortable', 'Uncomfortable'].map(option => <button type="button" key={option} className={comfort === option ? 'chosen' : ''} onClick={() => setComfort(option)}>{option}</button>)}</div><label htmlFor="journal-note">A note for today <span>Optional</span></label><textarea id="journal-note" value={note} onChange={event => setNote(event.target.value)} maxLength={1000} placeholder="Write only what you want to remember…" /><button className="button" disabled={pendingId === 'journal'}>{pendingId === 'journal' ? 'Saving…' : 'Save check-in'} <ArrowRight size={16} /></button></form>}
      {page === 'connected-care' && user.role === 'professional' && <div className="verification-callout"><LockKeyhole size={20} /><div><b>Clinical access follows verification and consent.</b><span>The backend has returned your current patient relationships. Patient information is only available through the authorized clinical workspace.</span></div></div>}
      {page === 'move-track' && <div className="privacy-callout"><ShieldCheck size={19} /><span>These are backend session records. This website does not open the camera or upload camera frames.</span></div>}
      {rows.length > 0 && <section className="data-panel"><div className="data-panel-head"><div><h2>{page === 'appointments' ? 'Your appointments' : page === 'wellbeing' ? 'Recent reflections' : page === 'move-track' ? 'Session history' : page === 'records' ? 'Available documents' : 'Connections'}</h2><p>{rows.length} record{rows.length === 1 ? '' : 's'} returned by SMA-Move.</p></div><FileText size={20} /></div><div className="data-list">{rows.map((row, index) => <article className="record-row" key={valueOf(row, 'id', 'appointment_id', 'session_uuid', 'document_id') || index}><span className="record-icon">{page === 'appointments' ? <CalendarDays size={17} /> : page === 'move-track' ? <Activity size={17} /> : page === 'wellbeing' ? <Heart size={17} /> : <FileText size={17} />}</span><div><b>{valueOf(row, 'title', 'appointment_title', 'mood', 'file_name', 'patient_name', 'full_name', 'session_uuid') || 'SMA-Move record'}</b><span>{valueOf(row, 'description', 'notes', 'status', 'appointment_date', 'created_at', 'completed_at') || 'Details are available in this record.'}</span></div><small>{valueOf(row, 'duration_seconds') ? `${Math.round(Number(row.duration_seconds) / 60)} min` : valueOf(row, 'status') || 'Available'}</small></article>)}</div></section>}
      {page !== 'dashboard' && page !== 'care-plan' && rows.length === 0 && !error && <EmptyState title={page === 'move-track' ? 'No sessions recorded yet' : 'Nothing to show yet'} detail="When information is available to your account, it will appear here." />}
    </>}
  </>
}

function EmptyState({ title, detail }) { return <div className="empty-state"><span className="empty-icon"><HeartHandshake size={22} /></span><h2>{title}</h2><p>{detail}</p></div> }
