import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useStore } from '../context/StoreContext';
import { useAuth } from '../context/AuthContext';
import { Summary } from './Cart';
import EmptyState from '../components/EmptyState';

const fields = [
  ['name', 'Name', 'text', 'name'],
  ['phone', 'Phone', 'tel', 'tel'],
  ['email', 'Email', 'email', 'email'],
  ['address', 'Address', 'text', 'street-address'],
  ['city', 'City', 'text', 'address-level2'],
  ['state', 'State', 'text', 'address-level1'],
  ['pin', 'PIN code', 'text', 'postal-code'],
  ['country', 'Country', 'text', 'country-name'],
];

export default function Checkout() {
  const { cart, setCart, orders, setOrders } = useStore();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    name: user?.name || '',
    phone: user?.phone_number || user?.phone || '',
    email: user?.email_address || user?.email || '',
    address: '', city: '', state: '', pin: '', country: 'India',
  });

  if (!cart.length) return <EmptyState title="Your bag is empty" />;

  const subtotal = cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
  const shipping = subtotal > 5000 ? 0 : 150;
  const set = (key, value) => setForm({ ...form, [key]: value });
  const place = () => {
    if (Object.values(form).some((value) => !value.trim())) {
      alert('Please complete your delivery details.');
      return;
    }
    const id = `SR-${1043 + orders.length}`;
    const order = {
      id, customer: form.name, date: new Date().toISOString().slice(0, 10),
      amount: subtotal + shipping, status: 'Pending', payment: 'Cash on Delivery',
      items: cart, address: form,
    };
    setOrders([order, ...orders]);
    setCart([]);
    navigate(`/order/${id}/confirmation`);
  };

  return <section>
    <h1>Checkout</h1>
    <div className="checkout">
      <div className="form">
        {user ? <p className="payment">Signed in as {user.name}. Your account details have been filled in.</p> :
          <p className="notice">Checking out as a guest? Fill in your details below, or <Link to="/signup">create an account</Link> to save them for next time.</p>}
        <h2>Customer information</h2>
        {fields.map(([key, label, type, autoComplete]) => <label key={key}>{label}
          <input name={key} type={type} autoComplete={autoComplete} value={form[key]} onChange={(event) => set(key, event.target.value)} />
        </label>)}
        <h2>Payment method</h2>
        <p className="payment">● Cash on Delivery</p>
        <p className="disabled">○ BHIM UPI — Coming soon</p>
        <button className="button" onClick={place}>Place order</button>
      </div>
      <Summary subtotal={subtotal} shipping={shipping} checkout />
    </div>
  </section>;
}
