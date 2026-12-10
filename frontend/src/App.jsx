import React, { useEffect, useState } from 'react';
import {
  Activity, AlertTriangle, Bell, Bot, CheckCircle2, ChevronRight, CloudRain,
  LayoutDashboard, MapPin, Package, Plus, RefreshCw, ShieldAlert, Truck,
  Users, X, Route, Inbox
} from 'lucide-react';

const API = 'http://127.0.0.1:5000/api';
const number = (value) => Number(value || 0).toLocaleString('en-IN');

async function api(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: options.body ? {'Content-Type': 'application/json', ...(options.headers || {})} : (options.headers || {}),
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.error || 'The server could not complete the request.');
  return body;
}

function App() {
  const [data, setData] = useState(null);
  const [page, setPage] = useState('Overview');
  const [notice, setNotice] = useState('');
  const [modal, setModal] = useState(null);
  const [selectedRequest, setSelectedRequest] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);

  async function loadData() {
    try {
      setData(await api('/dashboard'));
    } catch (error) {
      setNotice(error.message);
    }
  }

  useEffect(() => { loadData(); }, []);

  async function coordinate(request) {
    setSelectedRequest(request);
    setAnalysis(null);
    setLoading(true);
    try {
      setAnalysis(await api(`/requests/${request.id}/coordinate`, {method: 'POST'}));
    } catch (error) {
      setNotice(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function reviewPlan(planId, action) {
    setLoading(true);
    try {
      const result = await api(`/plans/${planId}/${action}`, {method: 'POST'});
      setNotice(result.message);
      setSelectedRequest(null);
      setAnalysis(null);
      await loadData();
    } catch (error) {
      setNotice(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function createRequest(form) {
    const result = await api('/requests', {method: 'POST', body: JSON.stringify(form)});
    setNotice(result.message);
    setModal(null);
    await loadData();
  }

  async function updateDelivery(deliveryId, progress) {
    try {
      const result = await api(`/deliveries/${deliveryId}/progress`, {method: 'POST', body: JSON.stringify({progress})});
      setNotice(result.message);
      await loadData();
    } catch (error) {
      setNotice(error.message);
    }
  }

  const navigation = [
    ['Overview', LayoutDashboard], ['Disasters', ShieldAlert], ['Weather', CloudRain],
    ['Relief Requests', Inbox], ['Supply Inventory', Package], ['Fleet Tracking', Truck],
    ['Delivery Plans', Route], ['Deliveries', Activity], ['AI Agent Center', Bot], ['Notifications', Bell]
  ];

  if (!data) {
    return <div className="loading-screen">
      <div className="loader"></div>
      <h2>ResQNet AI</h2>
      <p>Connecting to the local emergency operations center...</p>
      <button className="btn primary" onClick={loadData}>Retry connection</button>
      <p className="muted">Start Flask on port 5000 before opening this dashboard.</p>
    </div>;
  }

  const stats = [
    ['Active disasters', data.stats.active_disasters, 'Simulated incident watch', ShieldAlert, 'red'],
    ['Open relief requests', data.stats.open_requests, 'Awaiting coordination', Inbox, 'orange'],
    ['Available supply stock', data.stats.available_stock, 'Across local demo warehouses', Package, 'blue'],
    ['Active vehicles', data.stats.active_vehicles, 'Available in the fleet', Truck, 'green'],
  ];

  return <div className="app-shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-icon"><ShieldAlert size={22}/></div><div><strong>ResQNet <span>AI</span></strong><small>RESPONSE NETWORK</small></div></div>
      <div className="workspace-label">OPERATIONS</div>
      <nav>{navigation.map(([name, Icon]) => <button key={name} className={`nav-item ${page === name ? 'active' : ''}`} onClick={() => setPage(name)}>
        <Icon size={18}/><span>{name}</span>{page === name && <ChevronRight size={15} className="nav-chevron"/>}
      </button>)}</nav>
      <div className="sidebar-bottom"><div className="live-pill"><span className="pulse"></span> DEMO SYSTEM ONLINE</div><div className="profile"><div className="avatar">AD</div><div><b>Response Admin</b><small>Human approval mode</small></div></div></div>
    </aside>

    <main className="main">
      <header className="topbar">
        <div><div className="eyebrow">EMERGENCY OPERATIONS / {page.toUpperCase()}</div><h1>{page === 'Overview' ? 'Command Center' : page}</h1></div>
        <div className="top-actions"><div className="system-status"><span className="pulse"></span> Local demo services</div><button className="icon-btn" title="Refresh" onClick={loadData}><RefreshCw size={17}/></button><div className="date-chip">SIMULATED DATA</div></div>
      </header>

      {notice && <div className="notice"><span>{notice}</span><button onClick={() => setNotice('')}><X size={16}/></button></div>}

      {page === 'Overview' && <>
        <section className="incident-banner">
          <div className="incident-symbol"><CloudRain size={25}/></div>
          <div className="incident-copy"><div className="incident-tag"><span className="pulse"></span> ACTIVE INCIDENT · CRITICAL PRIORITY</div>
            <h2>{data.disasters[0]?.name || 'No active disaster'}</h2><p>Coordinating essential supplies and response resources across affected communities.</p></div>
          <div className="incident-meta"><span>AFFECTED PEOPLE</span><b>{number(data.disasters[0]?.affected_population)}</b></div>
          <div className="incident-meta"><span>WEATHER RISK</span><b className="risk-text">{data.weather[0]?.classification || 'Unknown'}</b></div>
        </section>
        <section className="stats-grid">{stats.map(([label, value, detail, Icon, tone]) => <div className="stat-card" key={label}>
          <div className={`stat-icon ${tone}`}><Icon size={19}/></div><div className="stat-label">{label}</div><div className="stat-value">{number(value)}</div><div className="stat-detail">{detail}</div>
        </div>)}</section>
        <section className="content-grid">
          <WeatherPanel weather={data.weather[0]}/>
          <div className="panel agents-panel"><div className="panel-heading"><div><span className="section-kicker">AUTONOMOUS WORKFLOW</span><h3>AI agent network</h3></div><button className="text-btn" onClick={() => setPage('AI Agent Center')}>View all <ChevronRight size={15}/></button></div>
            <div className="agent-mini-list">{[
              'Disaster Assessment','Weather Intelligence','Inventory Management','Fleet Management','Route Planning','Relief Coordination'
            ].map((name, index) => <div className="agent-mini" key={name}><div className="agent-dot"><Bot size={15}/></div><span>{name}</span><span className={index === 4 ? 'agent-review' : 'agent-ready'}>{index === 4 ? 'Review' : 'Ready'}</span></div>)}</div>
          </div>
        </section>
        <section className="panel requests-panel"><div className="panel-heading"><div><span className="section-kicker">PRIORITY QUEUE</span><h3>Recent relief requests</h3></div><button className="btn primary small-btn" onClick={() => setModal('request')}><Plus size={16}/> New request</button></div>
          <RequestTable requests={data.requests} onCoordinate={coordinate}/>
        </section>
      </>}

      {page === 'Disasters' && <section className="panel page-panel"><PageHeading title="Disaster incidents" kicker="SIMULATED INCIDENT REGISTER" action={() => setModal('disaster')} label="Add incident"/>
        <div className="table-wrap"><table><thead><tr><th>INCIDENT</th><th>LOCATION</th><th>TYPE</th><th>SEVERITY</th><th>AFFECTED</th><th>STATUS</th></tr></thead><tbody>{data.disasters.map(d => <tr key={d.id}><td><b>{d.name}</b></td><td>{d.location}</td><td>{d.disaster_type}</td><td><span className={`priority ${d.severity.toLowerCase()}`}>{d.severity}</span></td><td>{number(d.affected_population)}</td><td><span className="status-badge warning">{d.status}</span></td></tr>)}</tbody></table></div>
      </section>}

      {page === 'Weather' && <section className="panel page-panel"><PageHeading title="Simulated weather monitoring" kicker="NOT LIVE WEATHER"/>
        <div className="inventory-grid">{data.weather.map(w => <div className="inventory-card" key={w.id}><div className="inventory-top"><div className="supply-icon"><CloudRain size={20}/></div><span className={`status-badge ${w.classification === 'Safe' ? 'success' : w.classification === 'Dangerous' ? 'warning' : 'info'}`}>{w.classification}</span></div><h4>{w.location}</h4><p className="muted">{w.description}</p><div className="weather-metrics"><b>{w.rainfall_mm} mm</b><small>Rainfall</small><b>{w.wind_speed_kph} km/h</b><small>Wind</small></div></div>)}</div>
      </section>}

      {page === 'Relief Requests' && <section className="panel page-panel"><PageHeading title="Relief request queue" kicker="COMMUNITY NEEDS" action={() => setModal('request')} label="Create request"/><RequestTable requests={data.requests} onCoordinate={coordinate}/></section>}

      {page === 'Supply Inventory' && <section className="panel page-panel"><PageHeading title="Essential supply inventory" kicker="WAREHOUSE OPERATIONS" action={() => setModal('inventory')} label="Add item"/>
        <div className="inventory-grid">{data.inventory.map(item => <div className="inventory-card" key={item.id}><div className="inventory-top"><div className="supply-icon"><Package size={20}/></div><span className={item.quantity <= item.minimum_stock ? 'status-badge warning' : 'status-badge success'}>{item.quantity === 0 ? 'Out of stock' : item.quantity <= item.minimum_stock ? 'Low stock' : 'In stock'}</span></div><h4>{item.item_name}</h4><div className="stock-number">{number(item.quantity)} <small>{item.unit}</small></div><div className="stock-track"><div style={{width:`${Math.min(100,item.quantity/Math.max(item.minimum_stock*3,1)*100)}%`}}/></div><div className="stock-foot"><span>{item.warehouse_name}</span><span>Minimum: {item.minimum_stock}</span></div></div>)}</div>
      </section>}

      {page === 'Fleet Tracking' && <section className="panel page-panel"><PageHeading title="Vehicle fleet" kicker="SIMULATED GPS FEED" action={() => setModal('vehicle')} label="Add vehicle"/>
        <div className="map-demo"><div className="map-grid"></div><div className="map-road road-one"></div><div className="map-road road-two"></div><div className="map-label label-hub">RELIEF HUB</div>{data.vehicles.slice(0,3).map((v,i) => <div className={`map-pin ${i===0?'pin-one':i===1?'pin-two':'pin-three'}`} key={v.id}><Truck size={16}/><span>{v.vehicle_code}</span></div>)}<div className="map-zone">AFFECTED ZONE</div><div className="map-caption"><MapPin size={14}/> Illustrative locations · Not live GPS</div></div>
        <div className="vehicle-list">{data.vehicles.map(v => <div className="vehicle-row" key={v.id}><div className="vehicle-icon"><Truck size={19}/></div><div className="vehicle-info"><b>{v.vehicle_code} · {v.vehicle_type}</b><small>{v.driver_name} · {v.current_location}</small></div><span className={`status-badge ${v.availability==='Available'?'success':'warning'}`}>{v.availability}</span></div>)}</div>
      </section>}

      {page === 'Delivery Plans' && <PlanPage data={data} reload={loadData} notice={setNotice}/>}
      {page === 'Deliveries' && <DeliveryPage data={data} updateDelivery={updateDelivery}/>}
      {page === 'AI Agent Center' && <AgentPage logs={data.agent_logs}/>}
      {page === 'Notifications' && <NotificationPage notifications={data.notifications} reload={loadData}/>}

      <footer className="footer"><span>© 2026 ResQNet AI · Local prototype</span><span><span className="pulse"></span> Simulated emergency data</span></footer>
    </main>

    {modal && <FormModal type={modal} data={data} close={() => setModal(null)} createRequest={createRequest} reload={loadData} notice={setNotice}/>}
    {selectedRequest && <div className="modal-backdrop"><div className="modal wide-modal"><div className="modal-heading"><div><span className="section-kicker">MULTI-AGENT ANALYSIS</span><h2>Coordination review</h2></div><button className="icon-btn" onClick={() => {setSelectedRequest(null);setAnalysis(null)}}><X size={18}/></button></div>
      <div className="selected-request"><b>{selectedRequest.location}</b><span>{selectedRequest.required_supplies} · {selectedRequest.quantities} units · {selectedRequest.urgency} priority</span></div>
      {loading && !analysis ? <div className="analysis-loading"><div className="loader"></div><p>Specialist agents are evaluating the request...</p></div> : analysis && <>
        <div className="agent-result-list">{analysis.agents.map(a => <div className="agent-result" key={a.name}><div className="agent-result-icon"><Bot size={16}/></div><div><b>{a.name}</b><p>{a.reasoning || a.decision}</p></div><span className="status-badge info">{a.status}</span></div>)}</div>
        <div className={`coordinator-result ${analysis.plan.can_dispatch ? '' : 'blocked'}`}><div className="coordinator-title"><CheckCircle2 size={18}/><b>Coordinator recommendation</b></div><p>{analysis.plan.recommendation}</p>{analysis.plan.route && <small>Illustrative route: {analysis.plan.route.route} · Risk score {analysis.plan.route.risk_score}/100. Verify by emergency personnel.</small>}</div>
        <div className="modal-actions"><button className="btn secondary" onClick={() => {setSelectedRequest(null);setAnalysis(null)}}>Close</button>
          {analysis.plan.can_dispatch && <button className="btn primary" disabled={loading} onClick={async () => {
            const plans = await api('/plans');
            const plan = plans.find(p => p.request_id === selectedRequest.id);
            if (plan) await reviewPlan(plan.id, 'approve');
          }}><CheckCircle2 size={16}/> Approve demo plan</button>}
        </div>
      </>}
    </div></div>}
  </div>;
}

function WeatherPanel({weather}) {
  return <div className="panel weather-panel"><div className="panel-heading"><div><span className="section-kicker">ENVIRONMENTAL MONITOR</span><h3>Weather conditions</h3></div><span className={`status-badge ${weather?.classification === 'Safe' ? 'success' : 'warning'}`}>● {weather?.classification || 'Unknown'} risk</span></div><div className="weather-main"><div className="weather-art"><CloudRain size={48}/></div><div><div className="weather-title">{weather?.description?.replace('Simulated ', '') || 'No weather record'}</div><div className="muted">{weather?.location} · Simulated reading</div></div></div><div className="weather-alert"><AlertTriangle size={17}/><span>{weather?.classification === 'Dangerous' ? 'Avoid low-lying roads and verify conditions before operations.' : 'Re-check local conditions before any real response.'}</span></div><p className="footnote">SIMULATED weather data · Not an official forecast</p></div>;
}

function PageHeading({title, kicker, action, label}) {
  return <div className="panel-heading"><div><span className="section-kicker">{kicker}</span><h3>{title}</h3></div>{action && <button className="btn primary" onClick={action}><Plus size={16}/> {label}</button>}</div>;
}

function RequestTable({requests, onCoordinate}) {
  if (!requests.length) return <div className="empty-state">No relief requests yet.</div>;
  return <div className="table-wrap"><table><thead><tr><th>REQUEST / AREA</th><th>SUPPLY NEEDED</th><th>PEOPLE</th><th>PRIORITY</th><th>STATUS</th><th>ACTION</th></tr></thead><tbody>{requests.map(r => <tr key={r.id}><td><b>REQ-{String(r.id).padStart(3,'0')}</b><small>{r.location}</small></td><td>{r.required_supplies}<small>{number(r.quantities)} units</small></td><td>{number(r.affected_people)}</td><td><span className={`priority ${r.urgency.toLowerCase()}`}>{r.urgency}</span></td><td><span className={`status-badge ${r.status==='Delivered'?'success':r.status==='Dispatched'?'info':'warning'}`}>{r.status}</span></td><td><button className="action-link" disabled={['Dispatched','Delivered','Rejected'].includes(r.status)} onClick={() => onCoordinate(r)}>Coordinate <ChevronRight size={14}/></button></td></tr>)}</tbody></table></div>;
}

function PlanPage({data, reload, notice}) {
  const [plans, setPlans] = useState([]);
  useEffect(() => { api('/plans').then(setPlans).catch(error => notice(error.message)); }, []);
  async function review(id, action) {
    try {
      const result = await api(`/plans/${id}/${action}`, {method:'POST'});
      notice(result.message);
      setPlans(await api('/plans'));
      await reload();
    } catch (error) { notice(error.message); }
  }
  return <section className="panel page-panel"><PageHeading title="Human approval queue" kicker="NO REAL VEHICLES ARE DISPATCHED"/>
    {plans.length ? <div className="table-wrap"><table><thead><tr><th>PLAN</th><th>REQUEST</th><th>WAREHOUSE</th><th>VEHICLE</th><th>ROUTE RISK</th><th>STATUS</th><th>ACTION</th></tr></thead><tbody>{plans.map(p => <tr key={p.id}><td><b>PLAN-{String(p.id).padStart(3,'0')}</b></td><td>{p.location}</td><td>{p.warehouse_name}</td><td>{p.vehicle_code}</td><td>{number(p.route_risk)} / 100</td><td><span className={`status-badge ${p.status==='Approved'?'success':'warning'}`}>{p.status}</span></td><td>{p.status==='Proposed'?<><button className="action-link" onClick={() => review(p.id,'approve')}>Approve</button> <button className="action-link reject" onClick={() => review(p.id,'reject')}>Reject</button></>:<span className="muted">Reviewed</span>}</td></tr>)}</tbody></table></div> : <div className="empty-state">No plans yet. Coordinate a relief request first.</div>}
  </section>;
}

function DeliveryPage({data, updateDelivery}) {
  return <section className="panel page-panel"><PageHeading title="Delivery tracking" kicker="SIMULATED PROGRESS"/>
    {data.deliveries.length ? <div className="table-wrap"><table><thead><tr><th>DELIVERY</th><th>DESTINATION</th><th>VEHICLE</th><th>SUPPLIES</th><th>PROGRESS</th><th>STATUS</th><th>ACTION</th></tr></thead><tbody>{data.deliveries.map(d => {let allocated={};try{allocated=JSON.parse(d.allocated_supplies)}catch{};return <tr key={d.id}><td><b>DLV-{String(d.id).padStart(3,'0')}</b></td><td>{d.destination}</td><td>{d.vehicle_code}</td><td>{Object.entries(allocated).map(([k,v])=>`${v} ${k}`).join(', ')}</td><td><div className="progress"><div style={{width:`${d.progress}%`}}></div></div><small>{d.progress}%</small></td><td><span className={`status-badge ${d.status==='Delivered'?'success':'info'}`}>{d.status}</span></td><td>{d.status==='Delivered'?<span className="muted">Complete</span>:<button className="action-link" onClick={() => updateDelivery(d.id, Math.min(100,d.progress+25))}>Advance +25%</button>}</td></tr>})}</tbody></table></div> : <div className="empty-state">No deliveries approved yet.</div>}
  </section>;
}

function AgentPage({logs}) {
  const names = ['Disaster Assessment Agent','Weather Intelligence Agent','Inventory Management Agent','Fleet Management Agent','Route Planning Agent','Relief Coordination Agent'];
  return <section className="panel page-panel"><PageHeading title="Specialised AI agent center" kicker="RULE-BASED DECISION SYSTEM"/>
    <div className="agent-cards">{names.map((name,index)=><div className="agent-card" key={name}><div className="agent-card-icon"><Bot size={21}/></div><div className="agent-card-top"><b>{name}</b><span className="status-badge success">Configured</span></div><p>{logs.find(l=>l.agent_name===name)?.reasoning || 'Ready to receive structured request, inventory, weather, fleet, and route inputs.'}</p><div className="agent-card-footer"><span>Agent {String(index+1).padStart(2,'0')}</span><Activity size={15}/></div></div>)}</div>
  </section>;
}

function NotificationPage({notifications, reload}) {
  async function markRead(id) { await api(`/notifications/${id}/read`, {method:'POST'}); await reload(); }
  return <section className="panel page-panel"><PageHeading title="Alert and notification center" kicker="IN-APP OPERATIONS NOTICES"/>{notifications.length?<div className="notification-list">{notifications.map(n=><div className={`notification-row ${n.read?'read':''}`} key={n.id}><div className={`notification-icon ${n.severity}`}><AlertTriangle size={17}/></div><div><b>{n.title}</b><p>{n.message}</p><small>{n.created_at}</small></div>{!n.read&&<button className="action-link" onClick={()=>markRead(n.id)}>Mark read</button>}</div>)}</div>:<div className="empty-state">No notifications.</div>}</section>;
}

function FormModal({type,data,close,createRequest,reload,notice}) {
  const [form,setForm] = useState(type==='request'?{location:'',disaster_id:data.disasters[0]?.id||'',affected_people:'',required_supplies:data.inventory[0]?.item_name||'',quantities:'',urgency:'High'}:
    type==='disaster'?{name:'',location:'',disaster_type:'Flood',severity:'High',affected_population:'',latitude:'20.2961',longitude:'85.8245',status:'Active'}:
    type==='inventory'?{item_name:'',quantity:'',unit:'units',warehouse_id:data.inventory[0]?.warehouse_id||1,minimum_stock:''}:
    {vehicle_code:'',vehicle_type:'Supply truck',driver_name:'',capacity:'500',current_location:'',latitude:'20.2961',longitude:'85.8245'});
  async function submit(e) {
    e.preventDefault();
    try {
      if(type==='request') await createRequest({...form,disaster_id:form.disaster_id?Number(form.disaster_id):null,affected_people:Number(form.affected_people),quantities:Number(form.quantities)});
      else {
        const path=type==='disaster'?'/disasters':type==='inventory'?'/inventory':'/vehicles';
        await api(path,{method:'POST',body:JSON.stringify(form)});
        const label = type === 'disaster' ? 'Incident' : type === 'inventory' ? 'Inventory item' : 'Vehicle';
        notice(`${label} added successfully.`);
        await reload(); close();
      }
    } catch(error){ notice(error.message); }
  }
  const title=type==='request'?'Create relief request':type==='disaster'?'Add disaster incident':type==='inventory'?'Add inventory item':'Add vehicle';
  return <div className="modal-backdrop" onMouseDown={e=>{if(e.target===e.currentTarget)close()}}><form className="modal" onSubmit={submit}>
    <div className="modal-heading"><div><span className="section-kicker">OPERATIONS INPUT</span><h2>{title}</h2></div><button type="button" className="icon-btn" onClick={close}><X size={18}/></button></div>
    {type==='request'&&<>
      <label>Disaster<select value={form.disaster_id} onChange={e=>setForm({...form,disaster_id:e.target.value})}><option value="">General relief</option>{data.disasters.map(d=><option value={d.id} key={d.id}>{d.name}</option>)}</select></label>
      <label>Affected location<input required value={form.location} onChange={e=>setForm({...form,location:e.target.value})}/></label>
      <div className="form-row"><label>People affected<input required type="number" min="1" value={form.affected_people} onChange={e=>setForm({...form,affected_people:e.target.value})}/></label><label>Urgency<select value={form.urgency} onChange={e=>setForm({...form,urgency:e.target.value})}><option>Critical</option><option>High</option><option>Medium</option><option>Low</option></select></label></div>
      <div className="form-row"><label>Required supply<select value={form.required_supplies} onChange={e=>setForm({...form,required_supplies:e.target.value})}>{data.inventory.map(i=><option key={i.id}>{i.item_name}</option>)}</select></label><label>Quantity<input required type="number" min="1" value={form.quantities} onChange={e=>setForm({...form,quantities:e.target.value})}/></label></div>
    </>}
    {type==='disaster'&&<>
      <label>Incident name<input required value={form.name} onChange={e=>setForm({...form,name:e.target.value})}/></label><label>Location<input required value={form.location} onChange={e=>setForm({...form,location:e.target.value})}/></label>
      <div className="form-row"><label>Type<select value={form.disaster_type} onChange={e=>setForm({...form,disaster_type:e.target.value})}><option>Flood</option><option>Cyclone</option><option>Earthquake</option><option>Heavy Rainfall</option></select></label><label>Severity<select value={form.severity} onChange={e=>setForm({...form,severity:e.target.value})}><option>Critical</option><option>High</option><option>Medium</option><option>Low</option></select></label></div>
      <label>Affected population<input required type="number" min="0" value={form.affected_population} onChange={e=>setForm({...form,affected_population:e.target.value})}/></label>
    </>}
    {type==='inventory'&&<>
      <label>Item name<input required value={form.item_name} onChange={e=>setForm({...form,item_name:e.target.value})}/></label><div className="form-row"><label>Quantity<input required type="number" min="0" value={form.quantity} onChange={e=>setForm({...form,quantity:e.target.value})}/></label><label>Minimum stock<input required type="number" min="0" value={form.minimum_stock} onChange={e=>setForm({...form,minimum_stock:e.target.value})}/></label></div><div className="form-row"><label>Unit<input required value={form.unit} onChange={e=>setForm({...form,unit:e.target.value})}/></label><label>Warehouse ID<input required type="number" min="1" value={form.warehouse_id} onChange={e=>setForm({...form,warehouse_id:Number(e.target.value)})}/></label></div>
    </>}
    {type==='vehicle'&&<>
      <div className="form-row"><label>Vehicle code<input required value={form.vehicle_code} onChange={e=>setForm({...form,vehicle_code:e.target.value})}/></label><label>Type<select value={form.vehicle_type} onChange={e=>setForm({...form,vehicle_type:e.target.value})}><option>Supply truck</option><option>Relief van</option><option>Medical van</option></select></label></div><label>Driver name<input required value={form.driver_name} onChange={e=>setForm({...form,driver_name:e.target.value})}/></label><div className="form-row"><label>Capacity<input required type="number" min="1" value={form.capacity} onChange={e=>setForm({...form,capacity:e.target.value})}/></label><label>Current location<input required value={form.current_location} onChange={e=>setForm({...form,current_location:e.target.value})}/></label></div>
    </>}
    <div className="modal-actions"><button type="button" className="btn secondary" onClick={close}>Cancel</button><button className="btn primary" type="submit"><Plus size={16}/> Submit</button></div>
  </form></div>;
}

export default App;
