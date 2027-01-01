r"""
Cómo se lee cada carácter chino: el pinyin de una frase entera.

El programa que da el pinyin (pypinyin) mira palabra por palabra y se equivoca justo en lo más común: pone tonos donde van neutros
(爸爸 «bàbà»), lee 地 siempre «dì» y 得 siempre «dé», y cambia el tono de 一 y 不 solo a veces. Acá se decide así, en este orden:
  1. PALABRAS: las que corrijo a mano;
  2. la lista HSK, que trae la lectura de cada palabra con sus tonos neutros;
  3. pypinyin, para las demás palabras que conoce;
  4. REGLAS, para los caracteres que cambian según la frase (得, 地, 还, 长, 只...), y SOLOS si ninguna regla se aplica.
Al final se acomodan 一 y 不 según lo que viene después («bú shì», «yí ge», «yì tiān»), como en los libros del HSK.

Las REGLAS y SOLOS también van a web/mandarin-dict.json (instalador/armar_diccionario.py), para el celular sin la PC: por eso son
expresiones regulares que entienden igual Python y JavaScript.

Al cambiar algo de acá hay que subir VERSION: así se rehace el pinyin de los videos que ya estaban preparados.
"""
import functools
import re

VERSION = 2

HAN = re.compile(r"[㐀-鿿]")
SILABA = re.compile(r"[a-zv]+[1-5]")

# ---------------------------------------------------------------- palabras corregidas a mano
# Las que faltan en la lista HSK o tienen dos lecturas: va la de todos los días.
PALABRAS = {}
for _p in """
东西 dong1xi5, 东西方 dong1xi1fang1, 东西部 dong1xi1bu4, 多少 duo1shao5, 多多少少 duo1duo1shao3shao3, 好吃 hao3chi1, 便宜 pian2yi5, 起来 qi3lai2, 告诉 gao4su5,
出来 chu1lai2, 过去 guo4qu4, 过来 guo4lai2, 妻子 qi1zi5, 高中 gao1zhong1, 好事 hao3shi4, 地方 di4fang5, 地方法院 di4fang1fa3yuan4, 地方政府 di4fang1zheng4fu3,
女人 nv3ren2, 故事 gu4shi5, 所长 suo3zhang3, 结果 jie2guo3, 当时 dang1shi2, 重点 zhong4dian3, 生意 sheng1yi5, 说法 shuo1fa3, 好处 hao3chu4, 教学 jiao4xue2,
大夫 dai4fu5, 精神 jing1shen2, 土地 tu3di4, 尽快 jin3kuai4, 尽量 jin3liang4, 老公 lao3gong1, 当年 dang1nian2, 开通 kai1tong1, 转向 zhuan3xiang4, 大爷 da4ye5,
人家 ren2jia5, 恶心 e3xin1, 当天 dang4tian1, 看好 kan4hao3, 地道 di4dao5, 同行 tong2hang2, 言语 yan2yu3, 温和 wen1he2, 大方 da4fang5,
转动 zhuan4dong4, 款式 kuan3shi4, 结实 jie1shi5, 工夫 gong1fu5, 空地 kong4di4, 大都 da4dou1, 跟前 gen1qian2, 播种 bo1zhong3, 倒车 dao4che1, 照应 zhao4ying5,
好学 hao4xue2, 罢了 ba4le5, 正当 zheng4dang4, 当晚 dang4wan3, 片子 pian1zi5, 本事 ben3shi5, 倒数 dao4shu3, 说道 shuo1dao4, 为人 wei2ren2, 下场 xia4chang3,
澄清 cheng2qing1, 把手 ba3shou5, 琢磨 zuo2mo5, 口音 kou3yin1, 得罪 de2zui4, 本色 ben3se4, 冷战 leng3zhan4, 公道 gong1dao5, 分量 fen4liang4, 大意 da4yi5,
当日 dang4ri4, 摆设 bai3she5, 上头 shang4tou5, 裁缝 cai2feng5, 卷子 juan4zi5, 利害 li4hai4, 世故 shi4gu5, 出息 chu1xi5, 省事 sheng3shi4, 下调 xia4tiao2,
下载 xia4zai4, 脊梁 ji3liang5, 弹幕 dan4mu4, 刚刚 gang1gang1, 记住 ji4zhu4, 延误 yan2wu4, 泄露 xie4lou4, 懒得 lan3de5, 行家 hang2jia5, 势头 shi4tou5, 穿着 chuan1zhe5, 穿着打扮 chuan1zhuo2da3ban4,
谁 shei2, 谁知道 shei2zhi1dao4, 一场 yi1chang3, 真的 zhen1de5, 一流 yi1liu2, 第一个 di4yi1ge5, 整个 zheng3ge4, 各个 ge4ge4, 个个 ge4ge4, 一个个 yi1ge4ge4, 逐个 zhu2ge4,
挨个 ai1ge4, 个人 ge4ren2, 个子 ge4zi5, 不予 bu4yu3, 能不能 neng2bu5neng2, 电动车 dian4dong4che1, 笑话儿 xiao4hua5r5, 小偷儿 xiao3tou1r5,
太子 tai4zi3, 皇子 huang2zi3, 公子 gong1zi3, 公子哥 gong1zi3ge1, 才子 cai2zi3, 世子 shi4zi3, 王子 wang2zi3, 天子 tian1zi3, 父子 fu4zi3, 母子 mu3zi3, 弟子 di4zi3, 君子 jun1zi3,
孝子 xiao4zi3, 逆子 ni4zi3, 长子 zhang3zi3, 次子 ci4zi3, 幼子 you4zi3, 独子 du2zi3, 独生子 du2sheng1zi3, 养子 yang3zi3, 义子 yi4zi3, 私生子 si1sheng1zi3, 之子 zhi1zi3,
其子 qi2zi3, 贵子 gui4zi3, 赤子 chi4zi3, 浪子 lang4zi3, 游子 you2zi3, 学子 xue2zi3, 骄子 jiao1zi3, 臣子 chen2zi3, 亲子 qin1zi3, 妃子 fei1zi3, 童子 tong2zi3, 童子军 tong2zi3jun1,
男子 nan2zi3, 女子 nv3zi3, 男子汉 nan2zi3han4, 分子 fen4zi3, 原子 yuan2zi3, 原子弹 yuan2zi3dan4, 电子 dian4zi3, 离子 li2zi3, 质子 zhi4zi3, 中子 zhong1zi3, 粒子 li4zi3, 量子 liang4zi3,
因子 yin1zi3, 孔子 kong3zi3, 孟子 meng4zi3, 庄子 zhuang1zi3, 荀子 xun2zi3, 墨子 mo4zi3, 夫子 fu1zi3, 孔夫子 kong3fu1zi3, 精子 jing1zi3, 卵子 luan3zi3, 棋子 qi2zi3, 莲子 lian2zi3,
松子 song1zi3, 瓜子 gua1zi3, 子女 zi3nv3, 子孙 zi3sun1, 子弹 zi3dan4, 子弟 zi3di4, 弃子 qi4zi3, 死士 si3shi4,
小姐姐 xiao3jie3jie5, 小哥哥 xiao3ge1ge5, 大姐姐 da4jie3jie5, 大哥哥 da4ge1ge5, 小妹妹 xiao3mei4mei5, 小弟弟 xiao3di4di5, 老奶奶 lao3nai3nai5, 老爷爷 lao3ye2ye5,
孙子 sun1zi5, 嫂子 sao3zi5, 婶婶 shen3shen5, 婶子 shen3zi5, 伯伯 bo2bo5, 公公 gong1gong5, 婆婆 po2po5, 丈母娘 zhang4mu3niang2, 老婆 lao3po5, 媳妇 xi2fu5, 媳妇儿 xi2fu5r5, 儿媳妇 er2xi2fu5,
亲家 qing4jia5, 冤家 yuan1jia5, 东家 dong1jia5, 老人家 lao3ren2jia5, 闺女 gui1nv5, 丫头 ya1tou5, 妹夫 mei4fu5, 姐夫 jie3fu5, 外甥 wai4sheng5, 外甥女 wai4sheng5nv3, 弟兄 di4xiong5, 弟兄们 di4xiong5men5,
姥姥 lao3lao5, 娘娘 niang2niang5, 少爷 shao4ye5, 老爷 lao3ye5, 王爷 wang2ye5, 小王爷 xiao3wang2ye5, 奴才 nu2cai5, 丫鬟 ya1huan5, 格格 ge2ge5, 妖精 yao1jing5, 道士 dao4shi5, 伙计 huo3ji5, 街坊 jie1fang5,
大大 da4da5, 奶妈 nai3ma1, 宝贝 bao3bei4, 相公 xiang4gong5, 状元 zhuang4yuan5, 太监 tai4jian4, 先生们 xian1sheng5men5, 女士们 nv3shi4men5, 同学们 tong2xue2men5, 朋友们 peng2you5men5,
里头 li3tou5, 外头 wai4tou5, 下头 xia4tou5, 前头 qian2tou5, 后头 hou4tou5, 石头 shi2tou5, 木头 mu4tou5, 舌头 she2tou5, 骨头 gu3tou5, 馒头 man2tou5, 枕头 zhen3tou5, 念头 nian4tou5, 拳头 quan2tou5,
码头 ma3tou5, 斧头 fu3tou5, 砖头 zhuan1tou5, 苗头 miao2tou5, 苦头 ku3tou5, 派头 pai4tou5, 罐头 guan4tou5, 指头 zhi3tou5, 手指头 shou3zhi3tou5, 跟头 gen1tou5, 锄头 chu2tou5, 芋头 yu4tou5, 来头 lai2tou5, 看头 kan4tou5,
萝卜 luo2bo5, 胡萝卜 hu2luo2bo5, 黄瓜 huang2gua5, 馄饨 hun2tun5, 烧饼 shao1bing5, 石榴 shi2liu5, 玫瑰 mei2gui5, 蘑菇 mo2gu5, 蛤蟆 ha2ma5, 癞蛤蟆 lai4ha2ma5, 苍蝇 cang1ying5, 狐狸 hu2li5, 狐狸精 hu2li5jing1,
骆驼 luo4tuo5, 刺猬 ci4wei5, 下巴 xia4ba5, 尾巴 wei3ba5, 哑巴 ya3ba5, 结巴 jie1ba5, 巴掌 ba1zhang5, 衣裳 yi1shang5, 钥匙 yao4shi5, 扫帚 sao4zhou5, 灯笼 deng1long5, 月饼 yue4bing5, 被窝 bei4wo1, 首饰 shou3shi5,
功夫 gong1fu5, 意思 yi4si5, 有意思 you3yi4si5, 没意思 mei2yi4si5, 什么意思 shen2me5yi4si5, 见识 jian4shi5, 难处 nan2chu5, 长处 chang2chu5, 短处 duan3chu5, 折腾 zhe1teng5, 张罗 zhang1luo5, 吆喝 yao1he5, 吩咐 fen1fu5, 嘱咐 zhu3fu5,
数落 shu3luo5, 抬举 tai2ju5, 糟蹋 zao1ta5, 埋怨 man2yuan4, 打算 da3suan4, 估摸 gu1mo5, 寻摸 xun2mo5, 差事 chai1shi5, 搭理 da1li5, 答理 da1li5, 理会 li3hui4, 晓得 xiao3de5, 舍得 she3de5, 免得 mian3de5, 省得 sheng3de5, 认得 ren4de5,
使得 shi3de5, 记得 ji4de5, 懂得 dong3de5, 值得 zhi2de5, 显得 xian3de5, 觉得 jue2de5, 觉着 jue2zhe5, 变得 bian4de5, 长得 zhang3de5, 获得 huo4de2, 取得 qu3de2, 难得 nan2de2, 所得 suo3de2, 只得 zhi3de2, 
不得已 bu4de2yi3, 不得不 bu4de2bu4, 势在必得 shi4zai4bi4de2, 非得 fei1dei3, 总得 zong3dei3, 必得 bi4dei3, 得出来 de5chu1lai2, 听得出 ting1de5chu1, 看得出 kan4de5chu1, 听得出来 ting1de5chu1lai2, 看得出来 kan4de5chu1lai2, 得瑟 de4se5, 嘚瑟 de4se5, 得勒 de2lei5, 得嘞 de2lei5,
神气 shen2qi5, 小气 xiao3qi5, 大气 da4qi4, 阔气 kuo4qi5, 秀气 xiu4qi5, 傻气 sha3qi5, 淘气 tao2qi5, 娇气 jiao1qi5, 晦气 hui4qi5, 义气 yi4qi5, 糊涂 hu2tu5, 迷糊 mi2hu5, 暖和 nuan3huo5, 痛快 tong4kuai5, 勤快 qin2kuai5, 窝囊 wo1nang5,
邋遢 la1ta5, 啰嗦 luo1suo5, 哆嗦 duo1suo5, 新鲜 xin1xian1, 动静 dong4jing5, 学问 xue2wen5, 云彩 yun2cai5, 买卖 mai3mai5, 营生 ying2sheng5, 家伙 jia1huo5, 耽搁 dan1ge5, 磨蹭 mo2ceng5, 转悠 zhuan4you5, 晃悠 huang4you5, 嚷嚷 rang1rang5,
嘀咕 di2gu5, 念叨 nian4dao5, 叨叨 dao1dao5, 呼噜 hu1lu5, 打呼噜 da3hu1lu5, 哈欠 ha1qian5, 喷嚏 pen1ti5, 疙瘩 ge1da5, 衙门 ya2men5, 算盘 suan4pan5, 葫芦 hu2lu5, 甘蔗 gan1zhe5, 日子 ri4zi5, 清白 qing1bai2, 蹦跶 beng4da5,
这里 zhe4li5, 哪里 na3li5, 那里 na4li5, 家里 jia1li5, 手里 shou3li5, 嘴里 zui3li5, 屋里 wu1li5, 眼里 yan3li5, 城里 cheng2li5, 梦里 meng4li5, 夜里 ye4li5, 脸上 lian3shang5, 手上 shou3shang5, 头上 tou2shang5, 桌上 zhuo1shang5, 墙上 qiang2shang5,
街上 jie1shang5, 车上 che1shang5, 船上 chuan2shang5, 床上 chuang2shang5, 山上 shan1shang5, 天上 tian1shang5, 世界上 shi4jie4shang5, 历史上 li4shi3shang5, 
一个 yi1ge5, 两个 liang3ge5, 三个 san1ge5, 四个 si4ge5, 五个 wu3ge5, 几个 ji3ge5, 好几个 hao3ji3ge5, 这里面 zhe4li3mian4, 那里面 na4li3mian4, 这个 zhe4ge5, 那个 na4ge5, 哪个 na3ge5, 这些 zhe4xie1, 这边 zhe4bian5, 怎么着 zen3me5zhe5, 来着 lai2zhe5, 睡着 shui4zhao2, 睡着觉 shui4zhao2jiao4, 着火 zhao2huo3, 着急 zhao2ji2, 着凉 zhao2liang2, 着迷 zhao2mi2, 着魔 zhao2mo2, 着慌 zhao2huang1,
着手 zhuo2shou3, 着重 zhuo2zhong4, 着落 zhuo2luo4, 着想 zhuo2xiang3, 着装 zhuo2zhuang1, 着陆 zhuo2lu4, 着眼 zhuo2yan3, 着实 zhuo2shi2, 沉着 chen2zhuo2, 执着 zhi2zhuo2, 衣着 yi1zhuo2, 附着 fu4zhuo2,
封为 feng1wei2, 沦为 lun2wei2, 名为 ming2wei2, 称为 cheng1wei2, 成为 cheng2wei2, 作为 zuo4wei2, 认为 ren4wei2, 以为 yi3wei2, 行为 xing2wei2, 极为 ji2wei2, 颇为 po1wei2, 更为 geng4wei2, 较为 jiao4wei2, 甚为 shen4wei2, 大为 da4wei2, 所为 suo3wei2,
为荣 wei2rong2, 为友 wei2you3, 为奴 wei2nu2, 为父 wei2fu4, 为师 wei2shi1, 为臣 wei2chen2, 为妻 wei2qi1, 为夫 wei2fu1, 为主 wei2zhu3, 为生 wei2sheng1, 为止 wei2zhi3, 为例 wei2li4, 为首 wei2shou3, 为敌 wei2di2, 为伴 wei2ban4, 为难 wei2nan2, 为王 wei2wang2, 为期 wei2qi1,
为准 wei2zhun3, 为时 wei2shi2, 为时已晚 wei2shi2yi3wan3, 为国 wei4guo2, 为民 wei4min2, 为何 wei4he2, 为此 wei4ci3, 为啥 wei4sha2, 别为 bie2wei4, 就为 jiu4wei4, 是因为 shi4yin1wei4, 因为 yin1wei4, 为了 wei4le5,
中枪 zhong4qiang1, 中选 zhong4xuan3, 中奖 zhong4jiang3, 中毒 zhong4du2, 中计 zhong4ji4, 中招 zhong4zhao1, 中弹 zhong4dan4, 中邪 zhong4xie2, 中暑 zhong4shu3, 中风 zhong4feng1, 中箭 zhong4jian4, 中彩 zhong4cai3, 中意 zhong4yi4, 中标 zhong4biao1, 打中 da3zhong4, 猜中 cai1zhong4,
看中 kan4zhong4, 射中 she4zhong4, 击中 ji1zhong4, 命中 ming4zhong4, 选中 xuan3zhong4, 相中 xiang1zhong4, 说中 shuo1zhong4, 正中下怀 zheng4zhong4xia4huai2, 命中注定 ming4zhong1zhu4ding4,
还书 huan2shu1, 还钱 huan2qian2, 还债 huan2zhai4, 还清 huan2qing1, 还款 huan2kuan3, 还贷 huan2dai4, 还付 huan2fu4, 还手 huan2shou3, 还原 huan2yuan2, 还价 huan2jia4, 还嘴 huan2zui3, 还击 huan2ji1, 还礼 huan2li3, 还愿 huan2yuan4, 还没 hai2mei2, 还有 hai2you3, 还要 hai2yao4,
长发 chang2fa4, 短发 duan3fa4, 金发 jin1fa4, 黑发 hei1fa4, 白发 bai2fa4, 秀发 xiu4fa4, 假发 jia3fa4, 卷发 juan3fa4, 理发 li3fa4, 理发店 li3fa4dian4, 理发师 li3fa4shi1, 染发 ran3fa4, 烫发 tang4fa4, 剪发 jian3fa4, 脱发 tuo1fa4, 洗发水 xi3fa4shui3, 发型 fa4xing2, 发廊 fa4lang2, 发夹 fa4jia1, 毛发 mao2fa4, 头发 tou2fa5,
长大 zhang3da4, 长高 zhang3gao1, 长胖 zhang3pang4, 长相 zhang3xiang4, 长老 zhang3lao3, 长辈 zhang3bei4, 长官 zhang3guan1, 长公主 zhang3gong1zhu3, 长兄 zhang3xiong1, 长孙 zhang3sun1, 长史 zhang3shi3, 队长 dui4zhang3, 馆长 guan3zhang3, 店长 dian4zhang3, 组长 zu3zhang3, 会长 hui4zhang3, 团长 tuan2zhang3,
船长 chuan2zhang3, 机长 ji1zhang3, 部长 bu4zhang3, 省长 sheng3zhang3, 镇长 zhen4zhang3, 村长 cun1zhang3, 县长 xian4zhang3, 局长 ju2zhang3, 处长 chu4zhang3, 科长 ke1zhang3, 院长 yuan4zhang3, 班长 ban1zhang3, 家长 jia1zhang3, 校长 xiao4zhang3, 市长 shi4zhang3, 董事长 dong3shi4zhang3, 舰长 jian4zhang3,
首长 shou3zhang3, 酋长 qiu2zhang3, 族长 zu2zhang3, 长苏 chang2su1, 梅长苏 mei2chang2su1, 很长 hen3chang2, 太长 tai4chang2, 多长 duo1chang2, 那么长 na4me5chang2, 这么长 zhe4me5chang2, 长时间 chang2shi2jian1, 多长时间 duo1chang2shi2jian1, 长安 chang2an1, 长笑 chang2xiao4,
教书 jiao1shu1, 教课 jiao1ke4, 教给 jiao1gei3, 教你 jiao1ni3, 教我 jiao1wo3, 教他 jiao1ta1, 教她 jiao1ta1, 教会 jiao4hui4, 没教 mei2jiao1, 教人 jiao1ren2, 学会 xue2hui4,
睡午觉 shui4wu3jiao4, 午觉 wu3jiao4, 懒觉 lan3jiao4, 睡懒觉 shui4lan3jiao4, 睡觉 shui4jiao4, 一觉 yi1jiao4, 感觉 gan3jue2, 数一数 shu3yi5shu3, 数数 shu3shu4, 数不清 shu3bu5qing1, 数不胜数 shu3bu4sheng4shu3, 屈指可数 qu1zhi3ke3shu3,
背包 bei1bao1, 双肩背包 shuang1jian1bei1bao1, 背负 bei1fu4, 背黑锅 bei1hei1guo1, 背锅 bei1guo1, 当真 dang4zhen1, 当作 dang4zuo4, 当成 dang4cheng2, 上当 shang4dang4, 恰当 qia4dang4, 适当 shi4dang4, 妥当 tuo3dang5, 不当 bu4dang4, 理当 li3dang1, 权当 quan2dang4, 全当 quan2dang4,
干杯 gan1bei1, 干妈 gan1ma1, 干爹 gan1die1, 干妹 gan1mei4, 干妹妹 gan1mei4mei5, 干哥 gan1ge1, 干儿子 gan1er2zi5, 干女儿 gan1nv3er2, 干话 gan4hua4, 干净 gan1jing4, 能干 neng2gan4, 干活 gan4huo2, 干吗 gan4ma2, 干嘛 gan4ma2, 干啥 gan4sha2, 干什么 gan4shen2me5, 主干道 zhu3gan4dao4,
饼干 bing3gan1, 干脆 gan1cui4, 晒干 shai4gan1, 擦干 ca1gan1, 吹干 chui1gan1, 喝干 he1gan1, 烘干 hong1gan1, 若干 ruo4gan1,
挣钱 zheng4qian2, 挣到 zheng4dao4, 挣脱 zheng4tuo1, 挣扎 zheng1zha2, 脏话 zang1hua4, 脏水 zang1shui3, 脏衣服 zang1yi1fu5, 肮脏 ang1zang1, 心脏 xin1zang4, 内脏 nei4zang4, 肝脏 gan1zang4, 肾脏 shen4zang4, 五脏六腑 wu3zang4liu4fu3,
没差 mei2cha1, 有差 you3cha1, 差别 cha1bie2, 出差 chu1chai1, 差点 cha4dian3, 差劲 cha4jin4, 差不多 cha4bu5duo1, 差得多 cha4de5duo1, 倒霉 dao3mei2, 倒楣 dao3mei2, 推倒 tui1dao3, 摔倒 shuai1dao3, 病倒 bing4dao3, 晕倒 yun1dao3, 跌倒 die1dao3, 倒闭 dao3bi4, 倒塌 dao3ta1, 倒下 dao3xia4, 打倒 da3dao3,
倒是 dao4shi5, 倒水 dao4shui3, 倒茶 dao4cha2, 倒酒 dao4jiu3, 倒计时 dao4ji4shi2, 反倒 fan3dao4, 倒立 dao4li4, 无处 wu2chu4, 处处 chu4chu4, 何处 he2chu4, 四处 si4chu4, 各处 ge4chu4, 此处 ci3chu4, 别处 bie2chu4, 远处 yuan3chu4, 深处 shen1chu4, 高处 gao1chu4, 一处 yi1chu4, 少主 shao4zhu3, 少阁主 shao4ge2zhu3, 少侠 shao4xia2, 少帅 shao4shuai4, 少年 shao4nian2, 少女 shao4nv3, 少奶奶 shao4nai3nai5, 少夫人 shao4fu1ren5, 青少年 qing1shao4nian2,
蒙古 meng3gu3, 蒙古国 meng3gu3guo2, 蒙古人 meng3gu3ren2, 蒙古语 meng3gu3yu3, 蒙古族 meng3gu3zu2, 内蒙古 nei4meng3gu3, 内蒙 nei4meng3, 外蒙 wai4meng3, 外蒙古 wai4meng3gu3, 蒙元 meng3yuan2, 蒙奸 meng3jian1, 蒙化 meng3hua4,
冲着 chong4zhe5, 空着 kong4zhe5, 有空 you3kong4, 没空 mei2kong4, 抽空 chou1kong4, 炸鸡 zha2ji1, 炸酱面 zha2jiang4mian4, 油炸 you2zha2, 炸鱼 zha2yu2, 炸薯条 zha2shu3tiao2, 油条 you2tiao2, 调低 tiao2di1, 调高 tiao2gao1, 跑调 pao3diao4, 走调 zou3diao4, 声调 sheng1diao4, 语调 yu3diao4, 空调 kong1tiao2,
还珠格格 huan2zhu1ge2ge5, 重启 chong2qi3, 重做 chong2zuo4, 重来 chong2lai2, 重建 chong2jian4, 重生 chong2sheng1, 重逢 chong2feng2, 重播 chong2bo1, 重演 chong2yan3, 重写 chong2xie3, 重返 chong2fan3, 副将 fu4jiang4, 名将 ming2jiang4, 大将 da4jiang4, 主将 zhu3jiang4, 将领 jiang4ling3, 将士 jiang4shi4,
乐坊 yue4fang1, 乐器 yue4qi4, 乐队 yue4dui4, 音乐 yin1yue4, 撒旦 sa1dan4, 撒谎 sa1huang3, 撒娇 sa1jiao1, 起哄 qi3hong4, 可恶 ke3wu4, 厌恶 yan4wu4, 讨厌 tao3yan4, 拚命 pin1ming4, 出卖 chu1mai4, 朝堂 chao2tang2, 朝局 chao2ju2, 朝廷 chao2ting2,
没办法 mei2ban4fa3, 见过 jian4guo5, 侯爷 hou2ye5, 和气 he2qi5, 自在 zi4zai5, 系领带 ji4ling3dai4, 真是的 zhen1shi5de5, 穿上 chuan1shang5, 表面上 biao3mian4shang5, 时辰 shi2chen5, 拜拜 bai2bai2, 乌拉圭 wu1la1gui1, 有关系 you3guan1xi5, 老实说 lao3shi5shuo1, 知道 zhi1dao4, 怎么样 zen3me5yang4, 这么 zhe4me5, 那么 na4me5, 什么 shen2me5, 怎么 zen3me5, 为什么 wei4shen2me5, 要么 yao4me5, 多么 duo1me5, 什么时候 shen2me5shi2hou5, 有点 you3dian3, 眼看着 yan3kan4zhe5, 骑兵 qi2bing1, 藏书楼 cang2shu1lou2, 露面 lou4mian4, 露馅 lou4xian4, 露脸 lou4lian3,
一会 yi1hui4, 一会儿 yi1hui4r5, 等会儿 deng3hui4r5, 等一会儿 deng3yi1hui4r5, 不一会儿 bu4yi1hui4r5, 过会儿 guo4hui4r5, 待会 dai1hui4, 待会儿 dai1hui4r5, 多会儿 duo1hui4r5, 哥们儿 ge1men5r5, 哥们 ge1men5, 姐们儿 jie3men5r5, 爷们儿 ye2men5r5, 地儿 di4r5, 事儿 shi4r5, 今儿 jin1r5, 明儿 ming2r5, 昨儿 zuo2r5, 天儿 tian1r5,
女儿 nv3er2, 儿子 er2zi5, 婴儿 ying1er2, 幼儿 you4er2, 幼儿园 you4er2yuan2, 孤儿 gu1er2, 孤儿院 gu1er2yuan4, 胎儿 tai1er2, 少儿 shao4er2, 育儿 yu4er2, 健儿 jian4er2, 混血儿 hun4xue4er2, 新生儿 xin1sheng1er2, 宠儿 chong3er2, 男儿 nan2er2, 妻儿 qi1er2, 弃儿 qi4er2, 孩儿 hai2er2, 侄儿 zhi2er2, 猫儿 mao1er2, 鱼儿 yu2er2, 鸟儿 niao3er2,
幸运儿 xing4yun4er2, 花儿 hua1r5, 齐齐哈尔 qi2qi2ha1er3, 哈尔滨 ha1er3bin1, 尼克 ni2ke4
""".replace("\n", " ").split(","):
    _w, _n = _p.split()
    PALABRAS[_w] = SILABA.findall(_n)
SEPARAR = {*"一行 得了 不得 可得 还得 就得 都得 也得 又得 都会 完了 吹了 要好 好说 了却 如一 同人 能人 人道 为人 便道".split()}  # jieba las toma como una palabra, pero cada carácter se lee según la frase: 一行字 (háng), 一行人 (xíng)

# ---------------------------------------------------------------- caracteres sueltos
# Cómo se lee un carácter cuando va solo y ninguna regla dice otra cosa (los que no están, como diga pypinyin).
SOLOS = dict(p.split(":") for p in (
    "得:de5 地:di4 长:chang2 教:jiao1 脏:zang1 觉:jiao4 挣:zheng4 切:qie1 弹:tan2 嗯:en4 哦:o4 喔:o4 哇:wa5 个:ge5 谁:shei2 尽:jin4 哄:hong3 撒:sa3 调:tiao2 "
    "子:zi5 着:zhe5 过:guo4 了:le5 的:de5 还:hai2 只:zhi3 为:wei4 种:zhong4 倒:dao4 背:bei4 当:dang1 中:zhong1 假:jia3 转:zhuan3 空:kong1 少:shao3 待:dai4 "
    "数:shu4 行:xing2 吐:tu3 蒙:meng2 喂:wei4 量:liang4 重:zhong4 场:chang3 说:shuo1 都:dou1 要:yao4 看:kan4 听:ting1 打:da3 上:shang4 会:hui4 几:ji3 吗:ma5 吧:ba5 "
    "那:na4 离:li2 鸟:niao3 远:yuan3 号:hao4 读:du2 间:jian1 累:lei4 头:tou2 发:fa1 干:gan4 难:nan2 差:cha4 和:he2 将:jiang1 与:yu3 系:xi4 处:chu4 炸:zha4 铺:pu4 盛:sheng4 "
    "降:jiang4 圈:quan1 应:ying1 扎:zha1 露:lu4 供:gong1 挨:ai1 儿:er2 没:mei2 片:pian4 强:qiang2 藏:cang2 薄:bao2 扇:shan4 啊:a5 啦:la5 呢:ne5 嘛:ma5 呀:ya5 诶:ei4 欸:ei4 分:fen1"
).split())

_PERSONA = "我|你|您|他|她|它|们|咱|俺|谁|自己|大家|人家|殿下|陛下|本王|在下"
_NUM = "[一二两三四五六七八九十百千万亿几数半每某这那哪各多0-9]"

# {carácter: [(lo que hay antes, lo que viene después, lectura)]}. Vale la primera que se cumple. "Antes" y "después" llegan hasta el signo
# o el espacio más cercano; antes se mira desde el final ($ ya va puesto) y después desde el principio (^ ya va puesto).
REGLAS = {
    "得": [
        ("", "瑟", "de4"), ("[吃说动看碰摸怨急做去走听顾容少恨由等缺笑闹惹记认值算见要]不", "", "de5"), ("不", "", "de2"), ("(十分|真是|甚是|好生|身手|本事|功夫|不|非常)了", "$", "de2"), ("了", "了", "de2"), ("", "不(到(?!位)|着|偿)", "de2"), ("占|赢|博|夺|换|求|讨", "(一|了|先|头|满|来|个|好)", "de2"), ("(怎么|哪里|哪儿|什么时候|从哪)", "的", "de2"),
        ("^|便|可|方|自|才", "(之|天下|民心|人心|饶人)", "de2"),
        ("^", "(了|过|以|知|到|出|手|罪|奖|病|救|胜|失|意|体|逞|宠|第|来全|$)", "de2"),
        (f"^|{_PERSONA}|像|会|能|就|还|也|都|又|人|曾|曾经|已经", "(了|过)", "de2"), (f"^|{_PERSONA}|像|会|能|就|还|也|都|又|人", "(个|一个|一场|什么|这个|那个)?(大|重|怪|绝|急|小)?(病|癌|糖尿|感冒|流感|抑郁|肺炎|新冠|艾滋|奖|冠军|第[一二三]|高分|满分|精神病|心脏病)", "de2"),
        ("多|少|早|晚|远|近|好|坏|大|高|低|差|快|慢|美|丑|累|忙|热|冷|难|难看|懒", "", "de5"),
        (f"^|{_PERSONA}|这|那|还|也|就|都|又|可|只|总|非|必|必须|须|至少|起码|首先|一定|还是|肯定|恐怕|怕是|可能|估计|应该|大概|也许|所以|但|但是|不过|然后|最后|现在|今天|明天|今晚|明早|今年|每天|以后|时候|最好|反正|毕竟|早晚|迟早|一会|一会儿|待会|随时|永远|真|那么|这样|才|却|更|先|因此|否则|不然|要不|"
         "全|全都|事|事儿|天|年|月|周|趟|顿|小时|分钟|时间|钱|家电|婚宴|女的|男的|孩子|老板|公司|爸|妈|哥|姐|弟|妹|先生|小姐|人|再怎么着", "", "dei3"),
    ],
    "地": [
        (r"(.)\1|[一两几].{1,2}又?[一两几].{1,2}|不[^是]|也不.|有.有.|.声|.{2}(性|般|样|似的|然|力|劲|致|常|底|切|心|情|意|度|底|快|速|重|密|细|久|稳|静)", "(?!(上|下|里|中|面|方|板|点|区|铁|图|球|毯|道|主|位|产|检|标|址|步|带|段|窖|狱|震|儿|公园|的|是|了|$))", "de5"),
        ("[^这那哪一每两几半在满扫种倒落土当各我你他她们的块片亩处个之][^块片亩处寸种个的些们里之在是]", "(?!(上|下|里|中|面|方|板|点|区|铁|图|球|毯|道|主|位|产|检|标|址|步|带|段|窖|狱|震|儿|公园|的|是|了|$))", "de5"),
    ],
    "了": [(".不", "(?!解|了)", "liao3"), ("[^获取觉记赢博懂晓认舍懒显免省值使变难]得", "(吗|么|的|吧|啊|呢|嘛|谁|你|我|他|她|它|这|那|几|多久|主|$)", "liao3"),
           ("", "(得$|不得|不起|解|结|断|却|然|如指掌|事$|无(生趣|音讯|牵挂|痕迹|踪迹|新意))", "liao3")],
    "着": [("(睡|找|猜|点|逮|抓|够|见|碰|打|摸)", "(了|$)(?!.*呢)", "zhao2"), ("[^，。！？ ][不得]", "", "zhao2"), ("^|别|没|要|快|又|就|都|会|先|不|干|瞎", "(什么|啥|个|了|点)?(火|急|凉|迷|魔|慌|道)", "zhao2")],
    "过": [("^借", "($|一下|了)", "guo4"), ("[去吃喝看听见有做说想学爱买试讲写问玩打练读住坐用当教找谈帮借送穿戴开骑养拍唱交受犯结离生病死活哭笑骂吵睡办来提验算恋]|发生|参加|任职|结婚|离婚|经历|考虑|认识|见识|体验|尝试|研究|答应|后悔|喜欢|讨论|重复|使用|出现|杀|救|骗|伤害|想象|保证|承诺|联系|接触|合作|拥有|失去|放弃|改变|相信|怀疑|没那样|从没说", "(?!(来|去|程|期|年|节|日子|生日|夜|世|河|桥|马路|关|头|分|度|敏|瘾|得|不|几|了河))", "guo5")],
    "还": [
        ("(没|别|甭|不用|不)", "(?!是|有|得|要|想|行|可以|能|会|挺|没|不|真)", "huan2"), ("", "(钱|书|债|款|清|贷|命来|人情|个人情|个公道|个清白|俗|礼|愿)", "huan2"), ("把.*", "(给|你|我|他|她|回)", "huan2"),
        ("(不用|要|该|来|去|得|没|先|必须|肯定|早点|明天|就|会|能|快|没法|怎么|拿什么|归|偿|借了?|有借有|一定|慢慢|以后|改天|按时|到期)", "(了|啦|吗|吧|呢|啊|呀|的|$)", "huan2"),
        ("", "给(我|你|他|她|它|您|咱|人家|大家|.{1,3})(们|的)?(了|吧|吗|呢|啊|$)", "huan2"), ("", "(我|你|他|她|您)(们)?(的|钱|清白|一个|自由|公道|命|$|！)", "huan2"), ("", "(了|上了$|不起|不清|得起|得清)", "huan2"),
    ],
    "长": [
        ("越", "越(高|大|像|好看|漂亮|帅|胖|丑|歪|可爱|美)", "zhang3"), ("", "不(像|高|大|出|胖|开|好看)", "zhang3"), ("(国|族|军|家)之", "$", "zhang3"),
        ("", "(得|大|高|出|成|着|满|胖|啥|什么样|这样|那样|这么|那么|个|身体|肉|痘|毛|草|头发|记性|见识|本事|知识|残|歪|相|虫|脸|皱纹|在|的?(像|好看|漂亮|帅|丑|可爱|真))", "zhang3"),
        ("", "(公主|公子|老|辈|官|兄|孙|子|女|姐|嫂|史)", "zhang3"), ("(队|校|市|部|班|院|局|省|县|镇|村|厂|站|处|科|组|店|馆|团|舰|船|机|所|区|乡|连|营|旅|师|军|社|酋|族|董事|秘书|检察|家|会|理事|护士)", "", "zhang3"),
        ("梅", "", "chang2"), ("(时间|日子|头发|路|夜|话|裤子|袖子|衣服|太|很|这么|那么|多|变|更|越来越|有点|够|好|挺|特别|非常|比较|最|不|一样|还|米|寸|尺)", "", "chang2"), ("", "了", "zhang3"),
    ],
    "教": [("(信(了|这|那|什么)?个?|佛|道|宗|基督|天主|伊斯兰|回|邪|传|主|请|管|调|家)", "", "jiao4"), ("", "(室|育|授|师|练|材|堂|科书|养|训|学|会里|皇|徒|父|主|条|程|导|官|头|化|诲|唆|义)", "jiao4")],
    "觉": [("(感|知|视|听|触|味|嗅|错|幻|直|察|自|发|先|不|我|也|都|警|惊)", "", "jue2"), ("", "(得|着|醒|察|悟)", "jue2")],
    "只": [(f"{_NUM}|[0-9] ?|大|小|整|首", "(?!(是|有|能|会|要|想|不过|好|得|剩|知道|可|怕|差|需|为|因|管|顾|见|用|求|愿|觉|买|做|给|对|够|靠))", "zhi1")],
    "为": [
        ("(形容|解释|定义|划分|分|改编|编|译|翻译|命名|改名|更名|取名|任命|评|列|选|封|册立|立|尊|奉|拜|收|结|视|称|认|当|改|变|化|夺|转|升|降|定|誉|作|成|沦|引以|何|无|有所|所|难|人|最|尤|极|颇|更|较|大|甚|略|稍|广|深|合二|一分)", "", "wei2"),
        ("(以|把|将|视|称|认|当|尊|封|立|册立|选|奉|拜|夺|任命|改|译|分|划|列|学|引).{1,9}", "(?!(了|什么|啥|何|此|他好|她好|你好|我好))", "wei2"), ("", "(父|师|臣|妻|夫|王|友|敌|奴|荣|主|生|止|例|首|伴|准|时已|期|难|人|实|限|先|本|重|宜|妙|虎|患)", "wei2"),
    ],
    "种": [(f"{_NUM}|是|有|算|像|另|同|此|何|品|物|人|兵|变|特|工|语|绝|一", "(?!(树|花|菜|地(?!方|步|位|区|带|图)|田|草|上|下|瓜|果|水稻|粮))", "zhong3"), ("", "(类|族|子|种)", "zhong3")],
    "倒": [("(摔|推|病|晕|跌|打|扑|绊|累|压|难|卧|放|撞|吓|笑|滑|拉|扳|醉|倾|昏|栽|刮|吹|击|撂|踢|驳|迷|饿)", "", "dao3"), ("", "(向|下|在|了|地|闭|塌|霉|楣|台|戈|卖|手|胃|腾|班)", "dao3")],
    "背": [("", "(着|著|起|上|了|得动|不动|个)?(那|这|我|你|他|她|一)?(个|只|位)?(孩子|小孩|娃|书包|包|行李|枪|锅|债|黑锅|罪名|人|病人|伤员|柴|水|米|东西|骂名|他走|我走|你走|她走)", "bei1")],
    "当": [("(把|将|拿|认|视).{1,9}|就|只|权|全然?", "(?!(时|然|初|年|天|场|地|代|前|中|着|选|老师|医生|上|了|过|个|她|他的|你的|我的))", "dang4"), ("(你|别|不能.{0,2}|真)", "(我|他|她|人家|自己)(是|兄弟|朋友|傻|好|白)", "dang4")],
    "中": [("(打|射|击|猜|命|叨|砸|撞|踢|押|买|抽|考|刺|戳|选|看|相|说)", "(了|$|的)", "zhong4"), ("", "(了|过)?(大奖|头奖|头彩|彩票|枪|奖|毒|病毒|弹|箭|招|圈套|计|邪|暑|风了|标|意|蛊|暗算|埋伏|签|状元|举)", "zhong4"), ("(他|她|你|我|谁|又|没|都|快|会|要|能)", "(了|过)", "zhong4")],
    "假": [("(请|放|休|度|病|事|产|年假|暑|寒|婚|长|销|准|批|过|歇|节)(了|个|的|过|完)?(.{0,3}(天|个|周|月|年|次|段|小时)的?)?", "(?!(的|装|货|如|发|牙|话|设|钞|账|证))", "jia4")],
    "转": [("(围着?|绕着?|团团|打|直|晕头).{0,4}", "", "zhuan4"), ("", "(圈|悠|了?一圈|了?几圈|来转去|盘|轮)", "zhuan4")],
    "空": [("(有|没|没有|抽|得|得了|一|点|什么|哪有)", "(?!(气|军|调|间|中|城|姐|手|白))", "kong4"), ("", "(着|位|缺|隙|闲|地|房间|座|儿|出)", "kong4")],
    "少": [("", "(爷|阁主|庄主|侠|帅|将(?!就|来|会)|校|尉|奶奶|夫人|东家|掌柜|林寺)", "shao4"), ("^|的|那|这|个|位|美|老|贵|阔|恶|大", "(年|女(?!人|孩|的)|主|妇)", "shao4")],
    "待": [("", "(在|着|了|会|一会|一下|一天|一晚|几天|两天|多久|到|不下|不住|得住|够|过|这|那|家里|上一|下去|久)", "dai1")],
    "数": [("(地|来|去|再|会|要|先|慢慢|一起|一个个|我|你|他|她|它|们|别|能|就)", "", "shu3"), ("", "(一数|到|数$|了|着|不|得|钱|一下|清|完|绵羊|星星|三下|三声|[一二三]|人头)", "shu3")],
    "行": [("(干|做|入|进|懂|转|改|混|爱)(了|过|的)?(这|那|哪|一|几|两|同)?一?", "(?!(动|为|程|走|李|人|驶|吗|不行|了|啊|贿|政))", "hang2"), ("[一两几三四五六七八九十每第0-9]", "(字|诗|代码|泪|眼泪|热泪|树|大字|小字|文字|$)", "hang2")],
    "吐": [("(想|要|呕|快|吃|喝|晕|恶心|都|又|会|直|上)", "(?!(口水|槽|口|出|露|字|痰))", "tu4"), ("", "(了|血|奶|得|泻)", "tu4")],
    "蒙": [("(别|瞎|敢|想|又|能|会|被)", "(我|你|他|人|谁|的|对|骗|钱|了|到)", "meng1"), ("", "(谁|骗|对)", "meng1"), ("", "(古|元|奸|语|族)", "meng3"), ("(内|外|去|反|汉)", "", "meng3")],
    "喂": [("^", "$", "wei2")],
    "量": [("", "(一|体温|血压|身高|尺寸|好|个|了|身|三围)", "liang2")],
    "重": [("", "(新|复|来|做|建|生|逢|播|启|演|组|写|修|返|叠|合|申|庆|阳|拾|回|归|温|见|开|装|重|头再来)", "chong2"), ("(双|多|几|两|三|九|万|一|第.)", "(?!(要|点|量|伤|大|病|视|的))", "chong2")],
    "说": [("(游)", "", "shui4")],
    "都": [("迁|帝|陪", "", "du1")],
    "看": [("", "(守|家|门|护|管|押|着点|孩子)", "kan1")],
    "发": [("(头|白|黑|金|长|短|卷|秀|假|理|染|烫|剪|毛|脱|怒|洗|护)", "", "fa4"), ("", "(型|廊|卡|夹|丝|髻|际|胶|带|梢)", "fa4")],
    "干": [("(口|晒|擦|吹|烘|风|弄|喝|晾|饼|葡萄|豆腐|鱼|肉|流|哭|榨|抽|沥|吸|舔)", "", "gan1"), ("", "(了?一杯|了?这杯|杯|了?这一杯|净|燥|旱|脆|粮|货|洗|冰|枯|瘪|裂|柴|涩|爹|妈|妹|哥|姐|弟|儿子|女儿|亲|笑|瞪眼|等着|巴巴|干净净)", "gan1")],
    "难": [("免于|死于", "$", "nan4"), ("(灾|遇|落|逃|避|苦|危|空|罹|国|大|患|磨|劫|责|非|刁|发|殉|多灾多)", "(?!(以|道|过|受|得|免|怪|看|听|题|说|处|的|点|吗|搞|办|了|熬))", "nan4")],
    "差": [("(误|偏|温|时|反|落|逆|顺|公|色|视|级|价|贫富|代|没什么|有什么|没有|哪有|有)", "(?!(点|一|不|多|了|很|几|两|三|太|个))", "cha1"), ("(出|公|开小|当|兼|钦|邮|信|交|听)", "", "chai1"), ("", "(别|异|距|价|额|错|强人意)", "cha1"), ("", "(事|遣|使|役|旅)", "chai1")],
    "将": [("(大|小|老|主|副|名|武|少|中|上|猛|干|叛|败|点|麻|女|战|强|飞|部|爱|虎|门|良)", "(?!(要|会|在|来|于|是|不|军|被|以|由|成|与))", "jiang4"), ("", "(士|领(?!土|地|取|养|带|着|先|导|会|略|奖)|帅|才(?!能|会|是|有)|官(?!司|方|员)|门(?!口|打|关|锁|开|推|窗))", "jiang4")],
    "系": [("", "(好|上|紧|着|了|个|一条|一根)?(安全带|领带|鞋带|围巾|腰带|扣子|绳|丝带|围裙|蝴蝶结)", "ji4")],
    "处": [("(和|跟|与|同).{1,8}[^之好坏难用长短何某到各深远近高低别处]", "(呢|吗|吧|啊|了|得|不|$)", "chu3"), ("", "(对象|得来|不来|朋友|理|罚|境|方|分|决|于|女|暑|事|世|死|置|在)", "chu3"), ("(相|共|独|身|惩)", "", "chu3")],
    "炸": [("^(是|还是|或是)", "$", "zha2"), ("", "(鸡|鱼|酱|薯条|酥|虾|猪排|油条|丸子|着吃|的那种|茄|豆腐|春卷|串)", "zha2"), ("(油|煎|酥|是煎|是蒸，是|是蒸.*是|煮)", "", "zha2")],
    "铺": [("", "(床|好|上|着|了|开|满|路|平|地|一|设|垫|张|天|成|块|个|盖|在)", "pu1")],
    "盛": [("", "(饭|汤|一碗|一勺|碗|点|满|了|出|上|粥|菜|水|着|起来|放|一点)", "cheng2")],
    "降": [("(投|诱|招|归|劝|受|诈|纳)", "", "xiang2"), ("", "(服|伏|龙)", "xiang2")],
    "圈": [("(羊|猪|牛|马|鸡)", "", "juan4")],
    "应": [("(答|反|适|回|响|供|效|感|报|照|对|相|顺|呼|策|接|因|一呼百)", "", "ying4"), ("", "(付|对|用|邀|聘|战|急|酬|验|答|试|变|征|景|诊|援|召|承|和)", "ying4")],
    "扎": [("(包|捆|结)", "", "za1"), ("", "(头发|辫|马尾|个辫|小辫|领带|腰带|起来)", "za1"), ("挣", "", "zha2")],
    "露": [("", "(面|馅|脸|头|一手|怯|底|了馅|个脸|个面|两手|财|富|一小手|点马脚|出马脚)", "lou4")],
    "供": [("", "(着|起来|奉|上|品|桌|菩萨|佛)", "gong4"), ("(口|招|上|翻|逼|串)", "(?!给|应|养)", "gong4")],
    "挨": [("", "(打|骂|饿|揍|批|训|冻|宰|刀|枪|了?一?(顿|巴掌|刀|枪|下|拳)|过)", "ai2")],
    "没": [("(淹|沉|埋|出|吞|覆|湮|隐|神出鬼)", "(?!有|人|事|法|办)", "mo4"), ("", "(收|落了|入|顶|齿|过膝|过头顶)", "mo4")],
    "片": [("(唱|相|照|影|名|动画)", "(?!段|面|刻)", "pian4"), ("", "(子|儿)", "pian1")],
    "强": [("(勉|牵)", "", "qiang3"), ("", "(迫|求|词|人所难|颜欢笑|辩|逼)", "qiang3"), ("(倔)", "", "jiang4")],
    "藏": [("(西|宝|青|川|地|道|三|唐三)", "(?!着|在|起|了|有)", "zang4"), ("", "(族|语|文|传|历|獒|红花|青)", "zang4")],
    "薄": [("(单|微|浅|淡|刻|轻|菲|稀|厚此|日|喷|鄙|妄自菲)", "", "bo2"), ("", "(弱|情|命|利|荷|膜|礼|雾|暮|幸)", "bo2")],
    "分": [("(部|成|缘|过|充|水|养|身|名|本|安|辈|天|情|时|职|福|糖|盐|知识|积极|犯罪|恐怖|组|股|戏|月)", "(?!(手|开|别|离|析|享|配|钟|之|给|成|为|不|到|了|散|布|类|店|裂|明|组))", "fen4"), ("", "(量|外|子|内)", "fen4")],
    "会": [("", "(计)", "kuai4")],
    "几": [("(茶)", "", "ji1"), ("", "(乎|率|近)", "ji1")],
    "和": [("(暖|搅|掺|拌|热|软)", "", "huo5"), ("", "稀泥", "huo4"), ("^|会|在|先|来|帮|我|你|他|她|它|妈妈|奶奶|要|学", "(面(?!试|前|对|子|条|包|膜|具|容|孔|粉|霜|积)|泥)", "huo2")],
    "间": [("(离|无|中|相|黑白相)", "(?!(的|，|里|人|地|隔|断|层))$", "jian1"), ("", "(隔|谍|断|接|或|歇|距)", "jian4"), ("(离|反|无)", "", "jian4")],
    "哇": [("^", "", "wa1")],
    "调": [("", "(来|走|到|动|查|派|回|离|任|虎|兵|遣|人|几|一个|两|头|包|换|集|取|出|配|你|我|他|她|去|档|岗|职|监控|录像|资料)", "diao4"), ("(唱|曲|腔|跑|走|老|定)", "", "diao4")],
    "弹": [("(炸|核|导|氢|原子|榴|飞|枪|炮|催泪|烟雾|闪光|流|什么|颗|枚|中|防|投|装|防)", "", "dan4"), ("", "(药|壳|匣|头|孔|片|丸|弓|道)", "dan4")],
    "瑟": [("得|嘚", "", "se5")],
    "儿": [("(婴|幼|孤|胎|少|育|健|血|新生|宠|男|妻|弃|孩|侄|女|孙|我|吾|生|托|运|乞|[猫鱼羊马牛鸟狗虫蜂蝶风月云船])", "", "er2"), ("一", "半女", "er2"), ("^| |，", "", "er2"), ("", "(子|女|童|孙|时|媳|科|歌|戏|郎|皇|臣)", "er2"), (".", "", "r5")],
    "个": [("^|各|逐|挨|个", "", "ge4"), ("", "(人|子|性|体|头|别|儿|中|个)", "ge4")],
    "子": [("(太|皇|公|才|世|王|天|父|母|弟|君|孝|逆|长|次|幼|独|独生|养|义|私生|之|其|贵|赤|浪|游|学|骄|臣|亲|妃|童|男|女|原|电|离|质|粒|量|因|孔|孟|荀|墨|夫|精|卵|棋|莲|松|瓜|弃|爱|犬|竖|稚)", "", "zi3"), ("^", "", "zi3"), ("", "(女|孙|弹|弟|时|夜|宫|嗣|民|爵|公司)", "zi3")],
    "头": [("(石|木|舌|骨|馒|枕|念|拳|斧|砖|苗|里|外|前|后|上|下|苦|甜|派|罐|指|跟|锄|芋|来|丫|浪|势)", "(?!(发|脑|疼|痛|像|版|条|号|等|顶|晕|部|盔|绪))", "tou5")],
}

# ---------------------------------------------------------------- 一 y 不
_CIFRA = "零〇一二三四五六七八九十百千万亿0123456789"
_ANTES_YI1 = re.compile("(第|星期|礼拜|周|初|高|大|之)$")  # 第一, 星期一, 之一...: ahí 一 no cambia
_DETRAS_YI1 = re.compile("(月(?!亮)|号|年级|楼|班(?!人)|等奖|把手|线|流|审|中$|[零〇一二三四五六七八九0-9]|[是叫就]|的)")
_CUALES = {"这一", "那一", "哪一", "每一", "另一", "某一", "任一", "同一", "有一", "又一", "再一", "上一", "下一", "前一", "后一", "头一", "近一", "进一"}  # siguen con otra palabra
# 找不到, 听不懂, 打不开: "no poder". El 不 del medio va neutro
_NO_PUEDE = re.compile(
    "([找听看见说做买卖吃喝写读打走跑拿放穿戴碰摸抓接借等赶追受弄搞办抱搬抬提带骗救治修用花算付学记认猜闻收查感识达得遇赚挣争讲拍唱玩考练养管控免避逃躲留存停坐站睡挡拦拉推切剪洗擦装"
    "寄送交换改变解掉闭张睁回进出上下起离分合顶撑赔输赢杀死活生长想忍瞒来去少了住动瞧够谈跟配关忘]"
    "不(到|见|着(?![急火凉迷])|了(?![解起])|懂|清|完|出|动(?!手|脑|心|产|摇|用)|住(?!在|院|校)|掉|及|够|准|透|惯|通|起(?!床|来就|诉|作)|满|饱|明白|清楚|干净|停)"
    "|[打说比瞒忍逃躲赢斗争跑拗]不过(?!是)|[过回进下上出]不[来去]|[起合谈做醒]不来|[吃说动看碰摸怨急做去走听顾容少恨由等缺笑闹惹记认值算见要舍怪]不得|[打离走想看分睁抛甩放避躲切解推拉]不开(?!心|车|始|口|会)"
    "|[看说比配赶追跟考喝吃穿用关闭谈]不上(?!班|学|课|网|当)|[放装坐活住睡吃喝看留存容写听狠拉谈持撑说]不下(?!雨|雪|班|车|课|楼)|[做学睡吃写弄搞治修管照顾演唱练考]不好(?!意思|的|看|吃|听|喝))")

_MARCAS = {"a": "āáǎà", "e": "ēéěè", "i": "īíǐì", "o": "ōóǒò", "u": "ūúǔù", "v": "ǖǘǚǜ", "n": "nńňǹ"}


@functools.lru_cache(maxsize=4096)
def marcar(numero):
    """"hao3" -> "hǎo", "nv3" -> "nǚ", "r5" -> "r". Con varias sílabas juntas también: "zhong1guo2" -> "zhōngguó"."""
    if len(partes := SILABA.findall(numero)) > 1:
        return "".join(map(marcar, partes))
    base, tono = (numero[:-1], int(numero[-1])) if numero[-1:].isdigit() else (numero, 5)
    if tono < 5:
        k = next((base.index(v) for v in "ae" if v in base), None)
        if k is None:
            k = base.index("ou") if "ou" in base else max((i for i, ch in enumerate(base) if ch in "iouv"), default=0)
        base = base[:k] + _MARCAS.get(base[k], base[k] * 4)[tono - 1] + base[k + 1:]
    return base.replace("v", "ü")


def normal(numero):
    """Como los escribe la lista HSK ("lu:4", "Xi3", con espacios) -> sílabas pegadas, en minúscula y con v."""
    return re.sub(r"\s+", "", str(numero).lower().replace("u:", "v").replace("ü", "v"))


SIGNO = r"，。！？!?…,.;；：:、\s～~()（）\[\]【】—"
_ANTES, _DESPUES = re.compile(rf"[^{SIGNO}]*$"), re.compile(rf"[“\"‘'《「]?([^{SIGNO}]*)")
_CONTEXTO = {ch: [(re.compile(f"(?:{a})$"), re.compile(d), r) for a, d, r in rs] for ch, rs in REGLAS.items()}


# Lo que no va adentro de un nombre: si jieba lo pegó a algo, son dos palabras
_PEGADAS = re.compile("[的地得了着过还只为长不没也都就在是个我你他她它您咱很会要想能敢这那哪每几让给叫问说看跟把别再更最]")
_PRONOMBRE = re.compile("[我你他她它您咱]")


def para_el_celular():
    """Las reglas de acá, para web/mandarin-dict.json: web/offline.js las aplica igual (readPhrase)."""
    return {"signos": SIGNO, "reglas": REGLAS, "separar": sorted(SEPARAR), "cifras": _CIFRA, "yi_antes": _ANTES_YI1.pattern,
            "yi_despues": _DETRAS_YI1.pattern, "yi_cuales": sorted(_CUALES), "no_puede": _NO_PUEDE.pattern}


def suelto(texto, i):
    """La lectura de texto[i] según lo que tiene alrededor, o None si ni las reglas ni SOLOS la dicen."""
    ch = texto[i]
    if ch in _CONTEXTO:
        desde = texto[max(0, i - 24):i]
        antes = _ANTES.search(desde.rstrip() if re.search(r"\d\s+$", desde) else desde)[0]  # "800 只"
        despues = _DESPUES.match(texto, i + 1)[1]
        for a, d, lee in _CONTEXTO[ch]:
            if a.search(antes) and d.match(despues):
                return lee
    return SOLOS.get(ch)


class Lector:
    """jieba: el que separa en palabras. pypinyin(palabra) -> ["ni3", "hao3"]. conoce(palabra): si pypinyin la tiene en su lista.
    hsk: {palabra: ["ni3hao3", ...]} con las lecturas de la lista HSK."""

    def __init__(self, jieba, pypinyin, conoce, hsk):
        self.jieba, self.pypinyin, self.conoce, self.hsk = jieba, pypinyin, conoce, hsk
        self._palabra = functools.lru_cache(maxsize=20000)(self._una)
        for w in hsk:  # algunas de la lista jieba las parte: 不客气, 那时候, 老实说
            if w not in SEPARAR and len(list(jieba.cut(w))) > 1:
                jieba.suggest_freq(w, True)

    # ------------------------------------------------------------ palabras
    def _una(self, w):
        """Las sílabas de una palabra que está en alguna lista, o None."""
        if w in SEPARAR:
            return None
        if w in PALABRAS:
            return PALABRAS[w]
        n = len(w)
        suyo = [normal(x) for x in self.pypinyin(w)] if self.conoce(w) or w in self.hsk else None
        if suyo and w[-1] == "儿" and suyo[-1] in ("er2", "er5") and suelto(w, n - 1) == "r5":
            suyo[-1] = "r5"
        if suyo is not None and len(suyo) != n:
            suyo = None
        if w[-1] == "个" and suyo:  # 几个, 两个, 一百个
            return suyo[:-1] + ["ge5"]
        for lista in self.hsk.get(w, ()):
            s = SILABA.findall(lista)
            if len(s) != n:
                continue  # la lista trae algunas mal cortadas
            if suyo and w[-1] in "来去面":  # la lista las pone neutras solo a veces: mejor siempre igual, con su tono
                s = s[:-1] + [suyo[-1]]
            if s[-1] in ("er2", "er5") and w[-1] == "儿" and suelto(w, n - 1) == "r5":
                s = s[:-1] + ["r5"]
            return s
        if suyo is None:
            return None
        if not re.fullmatch(r"(.)\1(.)\2", w):  # 清清楚楚 no es 清 + 清楚 + 楚
            for k in range(n - 1):  # los neutros de las palabras de adentro: 好朋友 trae a 朋友
                s = self._una(w[k:k + 2]) if n > 2 and (w[k:k + 2] in PALABRAS or w[k:k + 2] in self.hsk) else None
                for j, x in enumerate(s or ()):
                    if x[-1] == "5" and x[:-1] == suyo[k + j][:-1]:
                        suyo[k + j] = x
        return suyo

    def _trozos(self, w):
        """Una palabra que ninguna lista trae, separada en las que sí: 昨天晚上 -> 昨天 + 晚上. Los caracteres que sobran van solos."""
        i = 0
        while i < len(w):
            n = next((n for n in range(min(4, len(w) - i), 1, -1) if n < len(w) and self._palabra(w[i:i + n])), 1)
            yield w[i:i + n]
            i += n

    def cortar(self, texto):
        """Como jieba, pero sin las palabras que inventa pegando otras: «地笑», «总没个», «他会»."""
        for w in self.jieba.cut(texto):
            if len(w) > 1 and _PEGADAS.search(w) and not self.jieba.dt.FREQ.get(w) and not self._palabra(w):
                yield from self.jieba.cut(w, HMM=False)
            else:
                yield w

    # ------------------------------------------------------------ la frase
    def leer(self, texto):
        """[(palabra, ["ni3", "hao3"])], y None en lugar de las sílabas para lo que no es chino."""
        out, pos = [], 0
        for w in self.cortar(texto):
            if not HAN.search(w):
                out.append((w, None))
                pos += len(w)
                continue
            trozos = [w] if len(w) > 1 and self._palabra(w) else list(self._trozos(w))
            # un nombre queda entero; 昨天晚上 son dos palabras, y 跟我来, tres
            silabas, juntas = [], any(len(t) < 2 for t in trozos) and not (len(trozos) > 1 and _PRONOMBRE.search(w))
            for t in trozos:
                s = self._palabra(t) if len(t) > 1 else None
                if s is None:
                    s = [suelto(texto, pos + k) or normal(self.pypinyin(ch)[0]) if HAN.match(ch) else ch for k, ch in enumerate(t)]
                silabas += s
                pos += len(t)
                if not juntas:
                    out.append((t, s))
            if juntas:
                out.append((w, silabas))
        return self._tonos(out)

    def _tonos(self, partes):
        """一 y 不 según lo que viene después; 是不是, 看一看 y 听不懂 llevan el del medio neutro."""
        chars = [(ch, p, k) for p, (w, s) in enumerate(partes) for k, ch in enumerate(w if s else "\0")]
        lee = {(p, k): x for p, (w, s) in enumerate(partes) if s for k, x in enumerate(s)}
        partes = [(w, list(s) if s else s) for w, s in partes]
        for i, (ch, p, k) in enumerate(chars):
            if ch not in "一不" or not partes[p][1] or partes[p][1][k][-1] == "5":
                continue
            frente = "".join(c for c, _, _ in chars[max(0, i - 4):i]).split("\0")[-1]
            cola = "".join(c for c, _, _ in chars[i + 1:i + 5]).split("\0")[0]
            sig = lee[chars[i + 1][1:]] if cola else ""
            w = partes[p][0]
            if frente and cola and frente[-1] == cola[0] and cola[0] not in "一不" and (ch == "不" or (cola[0] not in _CIFRA and frente[-2:-1] != "一")):
                nuevo = "yi5" if ch == "一" else "bu5"  # 看一看, 是不是; pero no 一个一个
            elif ch == "不":
                nuevo = "bu5" if frente and _NO_PUEDE.match(frente[-1] + ch + cola) else "bu2" if sig[-1:] == "4" and cola[0] != "不" else "bu4"
            else:
                fijo = (not cola or frente[-1:] in set(_CIFRA) or _ANTES_YI1.search(frente) or _DETRAS_YI1.match(cola)
                        or (cola[0] == "日" and frente[-1:] == "月") or (0 < k == len(w) - 1 and w not in _CUALES))
                nuevo = "yi1" if fijo else "yi2" if sig[-1] == "4" or cola[0] == "个" else "yi4"
            partes[p][1][k] = nuevo
        return partes
