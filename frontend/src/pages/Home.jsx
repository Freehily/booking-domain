import { useEffect, useState } from 'react';
import api from '../api';

function Home() {
  const [businesses, setBusinesses] = useState([]);

  useEffect(() => {
    api.get('/businesses')
      .then(res => setBusinesses(res.data))
      .catch(err => console.error('API error:', err));
  }, []);

  return (
    <div>
      <h1>Available Businesses</h1>
      <ul>
        {businesses.map(b => (
          <li key={b.business_id}>
            <strong>{b.name}</strong><br />
            {b.description} - {b.location}
          </li>
        ))}
      </ul>
    </div>
  );
}

export default Home;
