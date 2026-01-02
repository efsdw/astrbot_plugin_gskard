from astrbot.api.event import filter, AstrMessageEvent, MessageEventResult
from astrbot.api.star import Context, Star, register
from astrbot.api import logger
from astrbot.core.utils.astrbot_path import get_astrbot_plugin_path
from random import randint
import astrbot.api.message_components as Comp
from astrbot.api import AstrBotConfig

jiben = "jiben"
juntuan = "juntuan"
zhuangbei = "zhuangbei"
tuteng = "tuteng"
fashu = "fashu"
shenji = "shenji"
zuzhou = "zuzhou"
xianjing = "xianjing"

all_kard_types=[jiben,juntuan,zhuangbei,tuteng,fashu,shenji,zuzhou,xianjing]

class Buff:
    jinzijuepercent = 0
    def __init__(self,percent_jinzijue=0):
        jinzijuepercent = percent_jinzijue

@register("搞牌...启动!", "efsdw", "一个模拟GSkard抽牌系统的插件", "v1.0.0")
class GSkard(Star):
    def __init__(self, context: Context, config: AstrBotConfig):
        super().__init__(context)

        #定义配置文件
        self.config = config
        self.baned_group = config["cant_use_this_plugin"]


    async def initialize(self):
        """可选择实现异步的插件初始化方法，当实例化该插件类之后会自动调用该方法。"""

    #禁用该插件的群聊
    @filter.event_message_type(filter.EventMessageType.GROUP_MESSAGE)
    @filter.on_decorating_result()
    async def check_baned_group(self, event: AstrMessageEvent):
        group_id = event.get_group_id()

        if group_id:
            if(group_id in self.baned_group):
                yield event.plain_result("很遗憾地通知您\n该群聊禁用了搞牌插件.\n请加入搞牌群聊使用该插件: 1011598093")
                event.stop_event()
        else:
            return

    #注册一般抽牌命令
    @filter.command("抽牌")
    async def roll_a_kard(self, event: AstrMessageEvent):
        """抽取一张随机GSkard内的卡牌""" 

        got_kard = rollKard.roll_kard()
        #列表第一项为[0]为卡牌名称，后续为卡牌介绍的list
        #列表第二项为卡牌类型图片位置
        kard_lore = ""
        for i in range(1,got_kard[0].__len__()):
            kard_lore += got_kard[0][i]

        message_text = "你抽到了: " + got_kard[0][0] + "\n" + kard_lore
        
        chain = [
            Comp.Image.fromFileSystem(got_kard[1]),
            Comp.At(qq=event.get_sender_id()),
            Comp.Plain(message_text)
        ]

        logger.info(chain)
        yield event.chain_result(chain)
    
    #注册指定抽牌命令
    @filter.command("抽指定牌")
    async def roll_typely_kard(self, event: AstrMessageEvent, str_type: str):
        """抽取一张指定类型的随机GSkard内的卡牌""" 

        kard_type = rollKard.read_kard_type(str_type)

        if(kard_type):
            got_kard = rollKard.roll_typely_kard(kard_type)
        else:
            got_kard = rollKard.roll_kard()

        #列表第一项为[0]为卡牌名称，后续为卡牌介绍的list
        #列表第二项为卡牌类型图片位置
        kard_lore = ""
        for i in range(1,got_kard[0].__len__()):
            kard_lore += got_kard[0][i]

        message_text = "你抽到了: " + got_kard[0][0] + "\n" + kard_lore
        
        chain = [
            Comp.Image.fromFileSystem(got_kard[1]),
            Comp.At(qq=event.get_sender_id()),
            Comp.Plain(message_text)
        ]

        logger.info(chain)
        yield event.chain_result(chain)
    
    #注册查看牌库
    @filter.command("查看牌库")
    async def check_paiku(self, event: AstrMessageEvent, type: str, name: str):
        """查看牌库内指定卡牌的介绍""" 

        #创建列表
        got_kard = list()

        #介绍和图片加入
        got_kard.append(readFile.getKard(type, name))
        got_kard.append(readFile.getKardPicPath(type))

        #列表第一项为[0]为卡牌名称，后续为卡牌介绍的list
        #列表第二项为卡牌类型图片位置
        kard_lore = ""
        for i in range(1,got_kard[0].__len__()):
            kard_lore += got_kard[0][i]

        message_text = "你抽到了: " + got_kard[0][0] + "\n" + kard_lore
        
        chain = [
            Comp.Image.fromFileSystem(got_kard[1]),
            Comp.At(qq=event.get_sender_id()),
            Comp.Plain(message_text)
        ]

        logger.info(chain)
        yield event.chain_result(chain)

    async def terminate(self):
        """可选择实现异步的插件销毁方法，当插件被卸载/停用时会调用。"""

class readFile:
    @staticmethod
    def getKard(kardType, kardName) -> list[str]:
        result = list[str]()
        path = get_astrbot_plugin_path() + "//astrbot_plugin_gskard//paiku//" + kardType + "//" + kardName +".txt"
        try:
            with open(path, 'r',encoding="utf-8") as f:
                line = f.readline()  # 读取一行
                while line:
                    result.append(line)
                    line = f.readline()
            return result
        except:
            return ["你所查看的物品为滚木!"]
    @staticmethod
    def getKardPicPath(kardType) -> str:
        if(kardType in all_kard_types):
            path = get_astrbot_plugin_path() + "//astrbot_plugin_gskard//paiku//pics//" + kardType + ".png"
        else:
            path = get_astrbot_plugin_path() + "//astrbot_plugin_gskard//paiku//pics//gunmu.png"
        return path

class rollKard:
# execute store result score @s random run random value 1..110
# execute if score @s random matches 1..25 run scoreboard players add @s jibencishu 1
# execute if score @s random matches 26..45 run scoreboard players add @s juntuancishu 1
# execute if score @s random matches 46..55 run scoreboard players add @s zhuangbeicishu 1
# execute if score @s random matches 56..65 run scoreboard players add @s tutengcishu 1
# execute if score @s random matches 66..85 run scoreboard players add @s fashucishu 1
# execute if score @s random matches 86..90 run scoreboard players add @s shenjicishu 1
# execute if score @s random matches 91..100 run scoreboard players add @s zuzhoucishu 1
# execute if score @s random matches 101..110 run scoreboard players add @s xianjincishu 1
    @staticmethod
    def roll_kard_type() -> str:
        roll = randint(1,110)

        if(roll<=25):
            return jiben
        elif(roll<=45):
            return juntuan
        elif(roll<=55):
            return zhuangbei
        elif(roll<=65):
            return tuteng
        elif(roll<=85):
            return fashu
        elif(roll<=90):
            return shenji
        elif(roll<=100):
            return zuzhou
        else:
            return xianjing
    
    @staticmethod
    def roll_kard_with_type(type,buffs=Buff(0)) -> str:
        if(type==jiben):
            roll = randint(1,29)
            
            roll-=1
            if(roll==0):
                return "jiangshi"
            roll-=1
            if(roll==0):
                return "kulou"
            roll-=1
            if(roll==0):
                return "moyingman"
            roll-=1
            if(roll==0):
                return "juduzhizhu"
            roll-=1
            if(roll==0):
                return "zhizhu"
            roll-=1
            if(roll==0):
                return "lieyanren"
            roll-=1
            if(roll==0):
                return "nvwu"
            roll-=1
            if(roll==0):
                return "diaolingkulou"
            roll-=1
            if(roll==0):
                return "youzhushou"
            roll-=1
            if(roll==0):
                return "kulipa"
            roll-=1
            if(roll==0):
                return "shashoutu"
            roll-=1
            if(roll==0):
                return "manbing"
            roll-=1
            if(roll==0):
                return "mifeng"
            roll-=1
            if(roll==0):
                return "naogui"
            roll-=1
            if(roll==0):
                return "liulangzhe"
            roll-=1
            if(roll==0):
                return "xuanfengren"
            roll-=1
            if(roll==0):
                return "moyingren"
            roll-=1
            if(roll==0):
                return "zhaohai"
            roll-=1
            if(roll==0):
                return "weidaoshi"
            roll-=1
            if(roll==0):
                return "wurenji"
            roll-=1
            if(roll==0):
                return "jijingshanyang"
            roll-=1
            if(roll==0):
                return "nishi"
            roll-=1
            if(roll==0):
                return "ehun"
            roll-=1
            if(roll==0):
                return "xiaohuanyi"
            roll-=1
            if(roll==0):
                return "zhuling"
            roll-=1
            if(roll==0):
                return "yuangushouweizhe"
            roll-=1
            if(roll==0):
                return "mafeng"
            roll-=1
            if(roll==0):
                return "jishengchong"
            roll-=1
            if(roll==0):
                return "moyuguai"
        elif(type==juntuan):
            roll = randint(1,310)

            if(roll<=20):
                return "xingshizourou"
            if(roll<=25):
                return "errenchengjun"
            if(roll<=40):
                return "jieluexiaodui"
            if(roll<=55):
                return "wanglingdajun"
            if(roll<=70):
                return "diyuzhihuo"
            if(roll<=80):
                return "baozhajuntuan"
            if(roll<=90):
                return "mengduzhuaya"
            if(roll<=97):
                return "shenghaikongju"
            if(roll<=100):
                return "morilailin"
            if(roll<=105):
                return "zaieshuangxing"
            if(roll<=115):
                return "wufalianhui"
            if(roll<=125):
                return "chongzai"
            if(roll<=135):
                return "xiaozhukuaipao"
            if(roll<=145):
                return "shashouxiaodui"
            if(roll<=160):
                return "xiajieruqing"
            if(roll<=180):
                return "jufengguojing"
            if(roll<=190):
                return "huanyingtuoluo"
            if(roll<=200):
                return "zibaojuntuan"
            if(roll<=220):
                return "fengyongerzhi"
            if(roll<=225):
                return "shixuelangqun"
            if(roll<=235):
                return "wurenjiqun"
            if(roll<=245):
                return "wojilangchao"
            if(roll<=250):
                return "silingwushi"
            if(roll<=265):
                return "xiaoguidangjia"
            if(roll<=275):
                return "wuwangjiangshi"
            if(roll<=285):
                return "sanrenchengzhong"
            if(roll<=300):
                return "chengxuerru"
            if(roll<=310):
                return "shadiemeng"
        elif(type==zhuangbei):
            roll = randint(1,545)
            
            if(roll<=25):
                return "jinjian"
            if(roll<=45):
                return "tiejian"
            if(roll<=60):
                return "zuanshijian"
            if(roll<=65):
                return "xiajiehejinjian"
            if(roll<=75):
                return "dunpai"
            if(roll<=115):
                return "jinshengji"
            if(roll<=140):
                return "tieshengji"
            if(roll<=160):
                return "zuanshishengji"
            if(roll<=170):
                return "xiajiehejinshengji"
            if(roll<=185):
                return "tiefu"
            if(roll<=195):
                return "zuanshifu"
            if(roll<=205):
                return "busituteng"
            if(roll<=225):
                return "weihu"
            if(roll<=250):
                return "longxi"
            if(roll<=350):
                roll2 = randint(1,150)
                if(roll2<=20):
                    return "haiguilinjia"
                if(roll2<=40):
                    return "posuijianren"
                if(roll2<=60):
                    return "xieding"
                if(roll2<=80):
                    return "bianxiehuosai"
                if(roll2<=100):
                    return "xunjiezhiyu"
                if(roll2<=107):
                    return "linghunshougeqi"
                if(roll2<=117):
                    return "liuliyuanzhi"
                if(roll2<=124):
                    return "xuelingzhu"
                if(roll2<=140):
                    return "moyingjuanzhou"
                if(roll2<=150):
                    return "hunluanyuezhang"
            if(roll<=370):
                return "zhongchui"
            if(roll<=375):
                return "quanxidunpai"
            if(roll<=385):
                return "jianduandunpai"
            if(roll<=390):
                return "jingjidunpai"
            if(roll<=410):
                return "moyingdanbingzhuangbeijiaonang"
            if(roll<=430):
                return "nu"
            if(roll<=450):
                return "baopoxinxing"
            if(roll<=465):
                return "qingdianlipao"
            if(roll<=485):
                return "jingjibixian"
            if(roll<=500):
                return "dingxicunzhe"
            if(roll<=505):
                return "xiajiehejinfu"
            if(roll<=525):
                return "tiemao"
            if(roll<=540):
                return "zuanshimao"
            if(roll<=545):
                return "xiajiehejinmao"
        elif(type==tuteng):
            roll = randint(1,13)

            roll-=1
            if(roll==0):
                return "yang"
            roll-=1
            if(roll==0):
                return "niu"
            roll-=1
            if(roll==0):
                return "zhu"
            roll-=1
            if(roll==0):
                return "tu"
            roll-=1
            if(roll==0):
                return "baomao"
            roll-=1
            if(roll==0):
                return "ji"
            roll-=1
            if(roll==0):
                return "cunmin"
            roll-=1
            if(roll==0):
                return "tiekuilei"
            roll-=1
            if(roll==0):
                return "moguniu"
            roll-=1
            if(roll==0):
                return "liulangshangren"
            roll-=1
            if(roll==0):
                return "haigui"
            roll-=1
            if(roll==0):
                return "zhencebei"
            roll-=1
            if(roll==0):
                return "peiyangshi"
        elif(type==fashu):
            if(buffs.jinzijuepercent >= 0):
                roll = randint(1,100)
                if(roll <= buffs.jinzijuepercent):
                    return "jinzijue"

            roll = randint(1,53)
            
            if(roll==1):
                return "shenshengzhiguang"
            if(roll==2):
                return "chaotuoxili"
            if(roll==3):
                return "shijiaoganrao"
            if(roll==4):
                return "yuyanzaihuo"
            if(roll==5):
                return "guohechaiqiao"
            if(roll==6):
                return "shihuapifu"
            if(roll==7):
                return "shandianhongming"
            if(roll==8):
                return "fanzhuan"
            if(roll==9):
                return "langqunzhanshu"
            if(roll==10):
                return "sixingxuangao"
            if(roll==11):
                return "zhouranyingbao"
            if(roll==12):
                return "chunnuanhuakai"
            if(roll==13):
                return "qisihuisheng"
            if(roll==14):
                return "xinlingfenshao"
            if(roll==15):
                return "zaijijinhou"
            if(roll==16):
                return "xipai"
            if(roll==17):
                return "neiheyinbao"
            if(roll==18):
                return "sijiruchun"
            if(roll==19):
                return "shunshouqianyang"
            if(roll==20):
                return "wugufengdeng"
            if(roll==21):
                return "shuiliuyongdong"
            if(roll==22):
                return "beishuiyizhan"
            if(roll==23):
                return "jielue"
            if(roll==24):
                return "youchangjiedai"
            if(roll==25):
                return "chongzhu"
            if(roll==26):
                return "jinziqifeng"
            if(roll==27):
                return "xianxuezhuanhua"
            if(roll==28):
                return "yinnicangku"
            if(roll==29):
                return "zhanshishengchan"
            if(roll==30):
                return "jieshi"
            if(roll==31):
                return "shengchanling"
            if(roll==32):
                return "yizhiqusheng"
            if(roll==33):
                return "zhengxiu"
            if(roll==34):
                return "jinjidiaoqian"
            if(roll==35):
                return "duming"
            if(roll==36):
                return "manshui"
            if(roll==37):
                return "heishanyangzhiyong"
            if(roll==38):
                return "yingyuzhili"
            if(roll==39):
                return "zuzhouhujia"
            if(roll==40):
                return "wuyong"
            if(roll==41):
                return "diyu"
            if(roll==42):
                return "chunriying"
            if(roll==43):
                return "suanlawugujizhua"
            if(roll==44):
                return "tutengjinji"
            if(roll==45):
                return "chaorenzhili"
            if(roll==46):
                return "dusuqingxi"
            if(roll==47):
                return "lingdongjiangzhi"
            if(roll==48):
                return "xiemoshalv"
            if(roll==49):
                return "lengxiaoxixue"
            if(roll==50):
                return "bingfengdiaosu"
            if(roll==51):
                return "huanqingjiajie"
            if(roll==52):
                return "feishazoushi"
            if(roll==53):
                return "wukongburu"
        elif(type==shenji):
            roll=randint(1,26)

            if(roll==1):
                return "huoliquankai"
            if(roll==2):
                return "juechufengsheng"
            if(roll==3):
                return "linghungeshe"
            if(roll==4):
                return "shenglihaojiao"
            if(roll==5):
                return "shikongbengta"
            if(roll==6):
                return "xukonghuixiang"
            if(roll==7):
                return "youanjianglin"
            if(roll==8):
                return "feileishen"
            if(roll==9):
                return "wangzhibaoku"
            if(roll==10):
                return "jinfajiejie"
            if(roll==11):
                return "muyuankuanghuan"
            if(roll==12):
                return "lairichanghuan"
            if(roll==13):
                return "haogaowuyuan"
            if(roll==14):
                return "lingjia"
            if(roll==15):
                return "fuzhi"
            if(roll==16):
                return "fanxiangfeileishen"
            if(roll==17):
                return "shenzhiyishou"
            if(roll==18):
                return "tanyumohe"
            if(roll==19):
                return "pofuchengzhou"
            if(roll==20):
                return "quanfuwuzhuang"
            if(roll==21):
                return "lunpansiju"
            if(roll==22):
                return "fushenzuzhou"
            if(roll==23):
                return "mowangcanqu"
            if(roll==24):
                return "bianfeiweibao"
            if(roll==25):
                return "wentaipinghen"
            if(roll==26):
                return "ranjiweiguang"
        elif(type==zuzhou):
            roll=randint(1,14)

            if(roll==1):
                return "duantui"
            if(roll==2):
                return "zhangyan"
            if(roll==3):
                return "wuli"
            if(roll==4):
                return "jieduan"
            if(roll==5):
                return "hunluan"
            if(roll==6):
                return "chengmo"
            if(roll==7):
                return "wuxing"
            if(roll==8):
                return "kujie"
            if(roll==9):
                return "diandao"
            if(roll==10):
                return "pingbi"
            if(roll==11):
                return "zhongshang"
            if(roll==12):
                return "mimang"
            if(roll==13):
                return "shiyi"
            if(roll==14):
                return "huanhun"
        else:
            roll=randint(1,13)

            if(roll==1):
                return "shufashixiao"
            if(roll==2):
                return "shifaxiaogui"
            if(roll==3):
                return "jingxiahezi"
            if(roll==4):
                return "molifushi"
            if(roll==5):
                return "sunhaoguodu"
            if(roll==6):
                return "shusifangshou"
            if(roll==7):
                return "hewei"
            if(roll==8):
                return "yaoyuandeqiao"
            if(roll==9):
                return "laizishenchu"
            if(roll==10):
                return "qinglvqianmou"
            if(roll==11):
                return "youdi"
            if(roll==12):
                return "qianjunyifa"
            if(roll==13):
                return "toulianghuanzhu"
        return ""

    @staticmethod
    def roll_kard(buffs=Buff(0)) -> list[list]:
        kard_type = rollKard.roll_kard_type()
        kard_name = rollKard.roll_kard_with_type(kard_type,buffs)

        result = list()

        result.append(readFile.getKard(kard_type,kard_name))
        result.append(readFile.getKardPicPath(kard_type))

        return result

    @staticmethod
    def roll_typely_kard(roll_type, buffs=Buff(0)) -> list[list]:
        kard_type = roll_type
        kard_name = rollKard.roll_kard_with_type(kard_type,buffs)

        result = list()

        result.append(readFile.getKard(kard_type,kard_name))
        result.append(readFile.getKardPicPath(kard_type))

        return result
    
    @staticmethod
    def read_kard_type(str_type):

        if("基本" in str_type):
            return jiben
        if("军团" in str_type):
            return juntuan
        if("法术" in str_type):
            return fashu
        if("装备" in str_type):
            return zhuangbei
        if("图腾" in str_type):
            return tuteng
        if("诅咒" in str_type):
            return zuzhou
        if("陷阱" in str_type):
            return xianjing
        if("神迹" in str_type):
            return shenji
        return None
    