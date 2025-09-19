import React, {useEffect, useState} from 'react';
import axios from 'axios';
export default function Dashboard(){
  const [providers,setProviders]=useState([]);
  useEffect(()=>{ fetch(); },[]);
  async function fetch(){ const res = await axios.get('/api/providers/').catch(()=>({data:[]})); setProviders(res.data || []); }
  async function bookDemo(providerId){
    const dt = new Date(); dt.setDate(dt.getDate()+1); dt.setHours(10,0,0,0);
    const payload = { provider_id: providerId, customer_name: 'Demo User', customer_phone: '+10000000000', start_at: dt.toISOString(), duration_min: 30 };
    const res = await axios.post('/api/book/', payload).catch((e)=>{ alert('Booking failed'); console.error(e); return; });
    if(res && res.data && res.data.id) alert('Booked appointment id ' + res.data.id);
  }
  return (<div>
    <h2>Providers</h2>
    <table border='1' cellPadding='8'><thead><tr><th>Name</th><th>Email</th><th>Actions</th></tr></thead><tbody>{providers.map(p=>(<tr key={p.id}><td>{p.name}</td><td>{p.email}</td><td><button onClick={()=>bookDemo(p.id)}>Book Demo Slot</button></td></tr>))}</tbody></table>
  </div>);
}
