CODE = '3201'
PROJECT = '食品包装印版复用检索'
ROLE = '印前生产主管'
UI = False
MODULES = {'dieline_intent': {'name': 'dieline_intent',
                    'label': '工单与刀模约束',
                    'purpose': '解析工单、介质和印色要求',
                    'core': 'ticket.py'},
 'plate_editions': {'name': 'plate_editions',
                    'label': '印版版本账',
                    'purpose': '冻结已登记且有效的胶版修订',
                    'core': 'freeze.py'},
 'ink_recall': {'name': 'ink_recall',
                'label': '印色与标签检索',
                'purpose': '融合商品题词、刀模尺寸和印色覆盖三路证据',
                'core': 'postings.py'},
 'press_compatibility': {'name': 'press_compatibility',
                         'label': '机台与材料准入',
                         'purpose': '先拦截卷材、食品接触、印位、刀模尺寸和机型不兼容',
                         'core': 'guards.py'},
 'setup_estimate': {'name': 'setup_estimate',
                    'label': '换线与复用成本',
                    'purpose': '按色组前序、库位和启印废料计算代价',
                    'core': 'economics.py'},
 'plate_release': {'name': 'plate_release',
                   'label': '复用推荐与生产复核',
                   'purpose': '对比重制成本并输出复用建议、分数拆解与未入选账',
                   'core': 'shortlist.py'}}
