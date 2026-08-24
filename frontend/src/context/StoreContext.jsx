import {createContext,useContext,useEffect,useState} from 'react';
import {mockOrders} from '../data/mockOrders';
import {getProducts} from '../services/productService';
const C=createContext(); export const useStore=()=>useContext(C);
const saved=(key,fallback)=>JSON.parse(localStorage.getItem(key)||JSON.stringify(fallback));
const adaptProduct=p=>({...p,fabric:p.fabric||p.saree_type||'Saree',category:p.category?.name||'Saree',color:p.color||'—',inventory:p.stock_quantity||0,image:p.images?.[0]?.url?`http://127.0.0.1:5000${p.images[0].url}`:'/products/1.jpeg'});
export function StoreProvider({children}){
 const [products,setProducts]=useState([]),[catalogError,setCatalogError]=useState(''),[cart,setCart]=useState(()=>saved('embellishCart',[])),[wishlist,setWishlist]=useState(()=>saved('embellishWish',[])),[orders,setOrders]=useState(()=>saved('embellishOrders',mockOrders));
 useEffect(()=>{getProducts().then(data=>setProducts((data.products||[]).map(adaptProduct))).catch(()=>setCatalogError('Unable to load the current catalogue.'));},[]);
 useEffect(()=>localStorage.setItem('embellishCart',JSON.stringify(cart)),[cart]);useEffect(()=>localStorage.setItem('embellishWish',JSON.stringify(wishlist)),[wishlist]);useEffect(()=>localStorage.setItem('embellishOrders',JSON.stringify(orders)),[orders]);
 const addCart=p=>setCart(items=>{let existing=items.find(i=>i.id===p.id);return existing?items.map(i=>i.id===p.id?{...i,quantity:Math.min(i.quantity+1,p.inventory)}:i):[...items,{...p,quantity:1}]});
 const changeQty=(id,quantity)=>setCart(items=>quantity<1?items.filter(x=>x.id!==id):items.map(x=>x.id===id?{...x,quantity:Math.min(quantity,x.inventory)}:x));
 const toggleWish=p=>setWishlist(items=>items.some(x=>x.id===p.id)?items.filter(x=>x.id!==p.id):[...items,p]);
 return <C.Provider value={{products,setProducts,catalogError,cart,addCart,changeQty,setCart,wishlist,toggleWish,orders,setOrders}}>{children}</C.Provider>
}
