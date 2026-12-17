import { Link } from "react-router-dom";
import { ArrowRight, MapPin, Utensils, CalendarDays, Sparkles } from "lucide-react";
const Home = () => <div className="overflow-hidden">
  <section className="relative min-h-[650px] flex items-center bg-[#24170f] text-white">
    <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(20,12,7,.92),rgba(20,12,7,.45)),url('https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=2000&q=85')] bg-cover bg-center"/>
    <div className="relative container mx-auto px-6 py-24">
      <p className="mb-5 inline-flex items-center gap-2 rounded-full border border-white/30 bg-white/10 px-4 py-2 text-sm backdrop-blur"><Sparkles size={16}/> Kenyan flavours · Nairobi</p>
      <h1 className="max-w-3xl text-5xl font-black leading-tight md:text-7xl"><span className="brand-slide inline-block">K'Osewe Ranalo Foods</span></h1>
      <p className="mt-6 max-w-xl text-lg text-white/85 md:text-xl">A taste of Kenyan and Luo-inspired food culture. Explore dishes, discover the restaurant and send a table request.</p>
      <div className="mt-9 flex flex-wrap gap-4"><Link to="/menu" className="rounded-full bg-primary px-7 py-3 font-semibold text-white shadow-lg transition hover:-translate-y-1">Explore Menu <ArrowRight className="ml-2 inline" size={18}/></Link><Link to="/booking" className="rounded-full border border-white/60 px-7 py-3 font-semibold transition hover:bg-white hover:text-black">Book a Table</Link></div>
      <p className="mt-8 text-xs text-white/65">Independent demonstration website. Not an official restaurant website.</p>
    </div>
  </section>
  <section className="container mx-auto grid gap-6 px-6 py-16 md:grid-cols-3">
    {[{icon:Utensils,title:"Kenyan food culture",desc:"Explore a demo menu inspired by traditional Kenyan and Luo dishes."},{icon:CalendarDays,title:"Table requests",desc:"Send a reservation request and receive a reference number."},{icon:MapPin,title:"Find us in Nairobi",desc:"See the public map search for the Kimathi Street listing."}].map(x=><div key={x.title} className="rounded-3xl border bg-card p-7 shadow-sm transition hover:-translate-y-1 hover:shadow-xl"><x.icon className="mb-5 text-primary" size={30}/><h3 className="mb-2 text-xl font-bold">{x.title}</h3><p className="text-muted-foreground">{x.desc}</p></div>)}
  </section>
  <section className="bg-secondary/60 py-16"><div className="container mx-auto grid items-center gap-10 px-6 md:grid-cols-2"><div><p className="mb-2 font-semibold uppercase tracking-widest text-primary">Discover</p><h2 className="text-3xl font-bold md:text-4xl">Good food brings people together.</h2><p className="mt-4 leading-7 text-muted-foreground">Browse the sample menu, learn about the restaurant listing, or use the chat assistant for questions. Menu prices and live availability must be confirmed with the restaurant.</p><Link to="/about" className="mt-6 inline-block font-semibold text-primary">Our story <ArrowRight className="ml-1 inline" size={16}/></Link></div><img className="h-80 w-full rounded-3xl object-cover shadow-xl" src="https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=1200&q=85" alt="East African inspired meal"/></div></section>
</div>;
export default Home;
