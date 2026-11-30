// 在 retry-preview.mjs 的双设备测试数据上验证真实筛选，不调用付费AI。
async page=>{
 page.setDefaultTimeout(5000);const check=(v,m)=>{if(!v)throw Error(m);};
 await page.goto('http://127.0.0.1:18708/study/');
 await page.locator('#password').fill('local-preview-only');await page.locator('#login-form button').click();
 await page.waitForFunction(()=>document.querySelector('#device-filter').options.length===3);
 await page.locator('#device-filter').selectOption('second-device');await page.waitForFunction(()=>document.querySelector('#record-count').textContent==='1 次作答');
 check(await page.locator('.metric-value').first().innerText()==='1','统计未筛选');check((await page.locator('#records').innerText()).includes('第二设备专属题目'),'错误设备记录');check((await page.locator('#records').innerText()).includes('第二台电脑'),'来源缺失');
 await page.locator('.question-link').first().click();await page.locator('#detail[open]').waitFor();check((await page.locator('#detail-content').innerText()).includes('第二台电脑'),'详情来源缺失');await page.locator('[data-close="detail"]').click();
 await page.locator('#wrong-nav').click();await page.waitForFunction(()=>document.querySelector('#record-count').textContent==='0 次作答');
 await page.locator('#device-filter').selectOption('test');await page.waitForFunction(()=>document.querySelectorAll('#records tr').length>0);check(!(await page.locator('#records').innerText()).includes('第二台电脑'),'错题混入其他设备');
 await page.locator('#device-filter').selectOption('');await page.locator('#overview-nav').click();await page.waitForFunction(()=>document.querySelector('#record-count').textContent==='7 次作答');
 for(const width of [320,390,1280]){await page.setViewportSize({width,height:844});check(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'设备筛选造成横向溢出');}
 await page.locator('#device-filter').selectOption('second-device');await page.waitForFunction(()=>document.querySelector('#record-count').textContent==='1 次作答');
 await page.setViewportSize({width:320,height:844});await page.locator('#devices-nav').click();await page.locator('#devices[open]').waitFor();
 const row=page.locator('.device-row').filter({hasText:'第二台电脑'});await row.getByRole('button',{name:'改名',exact:true}).click();await row.getByRole('textbox',{name:'设备备注名称'}).fill('取消的备注');await row.getByRole('button',{name:'取消',exact:true}).click();check((await row.innerText()).includes('第二台电脑'),'取消改名生效');
 await row.getByRole('button',{name:'改名',exact:true}).click();await row.getByRole('textbox',{name:'设备备注名称'}).fill('小王的电脑');await row.getByRole('button',{name:'保存',exact:true}).click();
 await page.waitForFunction(()=>document.querySelector('#device-list').textContent.includes('小王的电脑'));
 check(await page.locator('#device-filter').inputValue()==='second-device','改名丢失筛选');check((await page.locator('#device-filter option:checked').innerText()).includes('小王的电脑'),'筛选名称未更新');check((await page.locator('#records').innerText()).includes('小王的电脑'),'历史名称未更新');
 check(await page.locator('#devices').evaluate(n=>n.scrollWidth<=n.clientWidth),'设备列表横向溢出');await page.locator('[data-close="devices"]').click();
 await page.reload();await page.waitForFunction(()=>document.querySelector('#device-filter').textContent.includes('小王的电脑'));
 return {renameAndCancel:'passed',deviceFilter:'passed',recordsAndDetailSource:'passed',wrongFilter:'passed',viewportWidths:[320,390,1280]};
}
