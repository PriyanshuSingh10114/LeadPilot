import {test,expect} from '@playwright/test'
test('operator workflow',async({page,request})=>{
 const token=process.env.API_TOKEN!
 const headers={Authorization:'Bearer '+token}
 const payload={event_id:crypto.randomUUID(),source_id:crypto.randomUUID(),message:'Intern seeking website next year, no budget',name:'Dev Anand',email:crypto.randomUUID()+'@example.org',consent:true}
 const responses=await Promise.all([1,2,3].map(()=>request.post('http://localhost:8000/api/webhooks/website',{headers,data:payload}).then(r=>r.json())))
 expect(responses.filter(r=>r.duplicate)).toHaveLength(2)
 await page.goto('/')
 await page.getByPlaceholder('Operator token').fill(token)
 const click=(name:string)=>page.getByRole('button',{name,exact:true}).click()
 await click('Sign in')
 await expect(page.getByText('Overview',{exact:true})).toBeVisible()
 for(const preset of ['Cold','Adversarial','Hot']){
 await page.getByText('Capture lead',{exact:false}).first().click()
 await click('instagram')
 await click(preset)
 await click('Submit event')
 const status=preset==='Cold'?'parked':preset==='Hot'?'booking in progress':'handed over'
 await expect(page.getByRole('heading',{name:status})).toBeVisible({timeout:15000})
 }
 await click('Tuesday 10 IST')
 await expect(page.getByRole('heading',{name:'meeting booked'})).toBeVisible({timeout:15000})
 await page.getByRole('button',{name:/Overview/}).click()
 await page.screenshot({path:'../docs/overview.png',fullPage:true})
 await page.getByRole('button',{name:/Evaluation/}).click()
 await expect(page.getByText('hot recall',{exact:false}).first()).toBeVisible()
})
