import { useEffect, useState } from "react";
import MenuCard from "@/components/MenuCard";
import { useToast } from "@/hooks/use-toast";
import { CartItem } from "@/components/Cart";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { apiUrl } from "@/lib/api";
interface MenuItem { id:string; name:string; category:string; price:number|null; description?:string; }
interface MenuProps { onAddToCart:(item:CartItem)=>void; }
const Menu=({onAddToCart}:MenuProps)=>{
 const {toast}=useToast();const [menuItems,setMenuItems]=useState<MenuItem[]>([]);const [filter,setFilter]=useState("all");const [loading,setLoading]=useState(true);
 useEffect(()=>{(async()=>{try{const res=await fetch(apiUrl("/api/menu"));if(!res.ok)throw new Error("Menu API unavailable");const data=await res.json();setMenuItems(Array.isArray(data)?data.map((x:any,i:number)=>({id:String(x.Item_ID||i),name:x.Name,category:x.Category,price:x.Price_KES==null?null:Number(x.Price_KES),description:x.Description})):[]);}catch(e){toast({title:"Menu unavailable",description:"Please check that the backend is running.",variant:"destructive"});}finally{setLoading(false);}})();},[toast]);
 const categories=["all",...Array.from(new Set(menuItems.map(x=>x.category)))];
 const shown=filter==="all"?menuItems:menuItems.filter(x=>x.category===filter);
 const add=(x:MenuItem)=>{onAddToCart({id:x.id,name:x.name,price:x.price??0,quantity:1});toast({title:"Added to cart",description:`${x.name} added. Final price is subject to confirmation.`});};
 if(loading)return <div className="flex min-h-[60vh] items-center justify-center">Loading menu...</div>;
 return <div className="min-h-screen bg-background"><div className="container mx-auto px-5 py-14"><div className="mb-10 text-center"><p className="font-semibold uppercase tracking-[.25em] text-primary">Taste of Kenya</p><h1 className="mt-3 text-5xl font-black">Explore the Menu</h1><p className="mx-auto mt-4 max-w-2xl text-muted-foreground">A sample selection inspired by Kenyan and Luo food culture. Current prices and availability must be confirmed with the restaurant.</p></div><Tabs value={filter} onValueChange={setFilter} className="mb-9"><TabsList className="mx-auto flex h-auto max-w-full flex-wrap justify-center">{categories.map(c=><TabsTrigger key={c} value={c}>{c==="all"?"All":c}</TabsTrigger>)}</TabsList></Tabs><div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">{shown.map(x=><div key={x.id} className="rounded-2xl border bg-card shadow-sm transition hover:-translate-y-1 hover:shadow-lg"><MenuCard name={x.name} category={x.category} price={x.price} onAddToCart={()=>add(x)}/>{x.description&&<p className="px-6 pb-5 text-sm text-muted-foreground">{x.description}</p>}</div>)}</div>{!shown.length&&<p className="py-12 text-center text-muted-foreground">No items in this category.</p>}</div></div>;
};
export default Menu;
