/* Storage adapter for bookings.
 *
 * The first release keeps bookings in the browser (localStorage) so the flow
 * works end to end on a static host. Before launch, swap the three functions
 * below for calls to the real store (Supabase is the recommendation in the
 * spec, section 11.4). Nothing else in the site talks to storage, so this is
 * the only file that changes.
 *
 * Supabase example (replace the body of save/find with these):
 *
 *   const SUPA = "https://<project>.supabase.co";
 *   const KEY  = "<anon key>";
 *   async function save(b){
 *     const r = await fetch(SUPA + "/rest/v1/bookings", {
 *       method:"POST",
 *       headers:{"apikey":KEY,"Authorization":"Bearer "+KEY,
 *                "Content-Type":"application/json","Prefer":"return=representation"},
 *       body: JSON.stringify(b)});
 *     return (await r.json())[0];
 *   }
 *   async function find(ref){
 *     // the table has no public select policy; this function returns one row
 *     const r = await fetch(SUPA + "/rest/v1/rpc/get_booking", {
 *       method:"POST",
 *       headers:{"apikey":KEY,"Authorization":"Bearer "+KEY,"Content-Type":"application/json"},
 *       body: JSON.stringify({ ref: ref })});
 *     const rows = await r.json();
 *     return (rows && rows[0]) || null;
 *   }
 */
var SSStore = (function () {
  var KEY = "ss_bookings_v1";

  function all() {
    try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { return []; }
  }
  function save(booking) {
    var list = all();
    list.unshift(booking);
    localStorage.setItem(KEY, JSON.stringify(list));
    return booking;
  }
  function find(ref) {
    var q = String(ref || "").trim().toUpperCase();
    var list = all();
    for (var i = 0; i < list.length; i++) {
      if (String(list[i].reference).toUpperCase() === q) return list[i];
    }
    return null;
  }
  return { all: all, save: save, find: find };
})();
