//JavaScript document
(function($){
    'use strict';
	// global variable
    var gTimer; // timer to get ddns_status
    var gCheckTimer; // timer to check ddns_status when login success
	var phddnsStatus = false;
    var bDualWan = false;	// be dual wan or not

    // This are constants used in ddns
    var DDNS_STATE_STOP = 0;
    var DDNS_STATE_READY = 1;
    var CONNECTING_SERVER = 2;
    var DDNS_STATE_UP = 3;
    var INVALID_URL = 4;
    var AUTH_FAIL = 5;

    var SERVICE_TYPE_NORMAL = 0;
    var SERVICE_TYPE_PRO = 1;
    var SERVICE_TYPE_BUS = 2;
    var SERVICE_TYPE_FLAGSHIP = 3;
    var SERVICE_TYPE_NONE = 4;

    var LINK_DOWN = 0;
    var LINK_CODE_PHYDOWN = 4;

    var MAX_USERNAME_LEN = 63;

	/*
		TP-DDNS域名服务商
	*/
	var ERR_CODE = 'error_code';
	var ENONE = 0;
	var statusCode = {'Failed':0,
		'Idle':1, 'Prepare':2,
		'Trying':3, 'Success':4,
		'Timeout':5, 'Max':6
	};

	var tpddnsList = [];
	var listTimeout = null;
	var bindTimeout = null;
	var unbindTimeout = null;
	var crtTimeout = null;
	var getNumTimeout = null;
	var refreshTimeout = null;
	var bindTpddnsStatus = false;
	var deviceLegality = true;
	var bindTpddnsName = '';
	var firDomain = '.tpddns.cn';
	var crtTpddnsFailTip = '';
	var routerNum = 0;

	var EINVACCOUNTIN = -22000;			/* 参数错误：如账号不合法 */
	var EDOUDOMAIN = -22001;			/* 域名已被注册 */
	var EOVERREGMAXDOMAIN = -22002;		/* 同一云账号注册域名数超过限制 */
	var EOVERBINDMAXDOMAIN = -22003;	/* 同一设备绑定域名数超过限制 */
	var EDOMAINBINDOTHER = -22004;		/* 域名已被绑定到其他设备 */
	var ENOBINDDOMIAN = -22005;			/* 设备未绑定域名 */
	var EINVSYSTEM = -22006;			/* 系统错误：如数据库操作失败 */
	var EINVDOMAINLENGTH = -51701;		/* 域名长度非法 */
	var EINVFIRSTLASTRAIL = -51702; 	/* "-"不能在首尾 */
	var EINVSUFFIX = -51703;			/* 非法顶级和一级域名 */
	var EINVDOMAINBLANK = -51704;		/* 域名为空 */
	var EINDOMAIN = -40316;					/* 非法的域名 */
	var EINVSENDREQMSGFAILED = -51217;			/* 发送请求失败 */
	var EINVCLOUDERRORPERMISSIONDENIED = -20002;			/* 请求超时 */

	var errStr = {
		invalidArg:"参数错误",
		systemErr:"系统错误",
		TPDDNSRegisted:"该域名已存在，请重新创建。",
		invDomainLimit:"域名已达上限，无法创建新域名。",
		TPDDNSBinded:"该设备已绑定域名，如要重新绑定其他域名，请先将路由器和域名解除绑定。",
		TPDDNSLogined:"该域名已被绑定到其他设备，请重新绑定。",
		TPDDNSUnbindDomain:"设备未绑定域名",
		TPDDNSNotBlank:"域名不能为空。",
		TPDDNSInvLen:"域名长度超出合法值，请重新输入。",
		TPDDNSInvLetter:"域名存在非法字符。",
		TPDDNSInvLink:"域名中“-”不能在首尾。",
		cloudReqTimeout: "请求超时，请重试" ,
		invSendReqMsgFailed:"发送请求失败，请重试。",
		unknown:"未知的错误，错误编号："
	};

	ready(loadSer);

	/* 错误处理函数 */
	function errHandle(code, objId)
	{
		var showStr = '';
		switch(code)
		{
		case ENONE:
			return true;
		case EINVACCOUNTIN:
			showStr = errStr.invalidArg;
			break;
		case EINVSYSTEM:
			showStr = errStr.systemErr;
			break;
		/* 创建域名 */
		case EDOUDOMAIN:
			showStr = errStr.TPDDNSRegisted;
			break;
		case EOVERREGMAXDOMAIN:
			showStr = errStr.invDomainLimit;
			break;
		/* 绑定域名 */
		case EOVERBINDMAXDOMAIN:
			showStr = errStr.TPDDNSBinded;
			break;
		case EDOMAINBINDOTHER:
			showStr = errStr.TPDDNSLogined;
			break;
		/* 解除域名绑定 */
		case ENOBINDDOMIAN:
			showStr = errStr.TPDDNSUnbindDomain;
			break;
		case EINVDOMAINBLANK:
			showStr = errStr.TPDDNSNotBlank;
			break;
		case EINVDOMAINLENGTH:
			showStr = errStr.TPDDNSInvLen;
			break;
		case EINDOMAIN:
			showStr = errStr.TPDDNSInvLetter;
			break;
		case EINVFIRSTLASTRAIL:
			showStr = errStr.TPDDNSInvLink;
			break;
		case EINVCLOUDERRORPERMISSIONDENIED:
			showStr = errStr.cloudReqTimeout;
			break;
		case EINVSENDREQMSGFAILED:
			showStr = errStr.invSendReqMsgFailed;
			break;
		default:
			showStr = errStr.unknown + code;
			break;
		}

		dismissLoading();

		if (typeof objId == 'undefined') {
			dialog({'content':showStr, 'close':true}, null);
		}
		else {
			$('#' + objId).css({'visibility':'visible'});
			$('#' + objId + ' span').text(showStr);
		}

		return false;
	}

	function showDouBtn(str, retryStr, retryFun) {
		dismissLoading();
		dialog({
			content:str,
			close:false,
			buttongroup:{
				left:l('cancel'),
				right:l('again')
			}
		}, function (answer){
			if (answer) {
				loading(retryStr, false);
				retryFun();
			}
		});
	}

	function showPage(id) {
		$('#tpddnsLoadingDiv, #tpddnsLoadFailDiv, #unbind_tplinkId, #tpddns_list_content, #refresh_list').addClass('hidden');
		$('#' + id).removeClass('hidden');
	}

	function reconnect(){
		var waitHd, queryHd;

		function connectStatusVerify(){
			var data = {'method':'get', 'cloud_status':{'name':'client_info'}, 'network':{'name':['wan_status']}, 'cloud_config':{'name':['device_legality', 'device_status']}};
			if (bDualWan){
				data.network.name.push('wan2_status');
			}
			callAjax(data, function(result){
				if (ENONE == parseInt(result[ERR_CODE])){
					var connectStatus = parseInt(result.cloud_status.client_info.connect_status);
					var wanStatus = result.network.wan_status;
					var wan2Status = result.network.wan2_status;
					var bindStatus = parseInt(result.cloud_config.device_status.bind_status);

					if (parseInt(wanStatus.link_status) == LINK_DOWN && parseInt(wanStatus.error_code) == LINK_CODE_PHYDOWN &&
						(!wan2Status || (parseInt(wan2Status.link_status) == LINK_DOWN) && (parseInt(wan2Status.error_code) == LINK_CODE_PHYDOWN))){
						clearTimeout(queryHd);
						showPage('tpddnsLoadFailDiv');
						return;
					}

					deviceLegality = result.cloud_config.device_legality.illegal != 1;
					if (false == deviceLegality){
						clearTimeout(queryHd);
						showPage('tpddnsLoadFailDiv');
						return;
					}

					if (connectStatus == 1){
						if (bindStatus == 1){
							getDutNumFromSer(function() {
								tpddnsListFromSer(function() {
									clearTimeout(waitHd);
									showPage('tpddns_list_content');
									$('#refresh_list').removeClass('hidden');
									fillTpddnsList();
									isOverNum(routerNum);
								}, function(){
									clearTimeout(waitHd);
									showPage('tpddnsLoadFailDiv');
								});
							}, function(){
								clearTimeout(waitHd);
								showPage('tpddnsLoadFailDiv');
							});
						} else {
							clearTimeout(waitHd);
							showPage('unbind_tplinkId');
						}
					} else {
						queryHd = setTimeout(connectStatusVerify, 1000);
					}
				}
			});
		}

		showPage('tpddnsLoadingDiv');

		var data = {'method':'do', 'cloud_config':{'reconnect':{'reconnect_time':1}}};
		callAjax(data, function(result){
			if (ENONE == parseInt(result[ERR_CODE])){
				connectStatusVerify();
				waitHd = setTimeout(function(){
					clearTimeout(queryHd);
					showPage('tpddnsLoadFailDiv');
				}, 20*1000);
			} else {
				showPage('tpddnsLoadFailDiv');
			}
		});
	}

	/* 加载服务商 */
	function loadSer() {
		var data = {'method':'get', 'ddns':{'name':['ddns_status', 'tpddns']}, 'cloud_config':{'name':'device_status'}};

		callAjax(data, function(result) {
			if (ENONE == parseInt(result[ERR_CODE]))
			{
				var orayStatus = parseInt(result.ddns.ddns_status.status);
				var tpddnsStatus = parseInt(result.ddns.tpddns.is_used);
				var bindStatus = parseInt(result.cloud_config.device_status.bind_status);

				if ((DDNS_STATE_UP == orayStatus || DDNS_STATE_READY == orayStatus || CONNECTING_SERVER == orayStatus) && (0 == bindStatus || (0 == tpddnsStatus && 1 == bindStatus)))
				{
					$.mobile.changePage('#ddns_main_page');
					ddnsInitDataCallback(result);
				}
				else
				{
					$.mobile.changePage('#tpddns_load_page');
					connectCloud();
				}
			}
		});
	}

	/* 判断是否连上云服务器 */
	function connectCloud(){
		var reqData = {'cloud_status':{'name':'client_info'},'cloud_config':{'name':['device_legality']},'function':{'name':'new_module_spec'},'method':'get'};

		showPage('tpddnsLoadingDiv');

		callAjax(reqData, function(result){
			if (0 == parseInt(result.error_code)){
				var connectStatus = result.cloud_status.client_info.connect_status;
				bDualWan = result['function'].new_module_spec.wan2_rate !== undefined;
				if (1 == parseInt(connectStatus)){ /* 连上云 */
					bindTpId();
				} else {
					showPage('tpddnsLoadFailDiv');
				}
			}
		});
	}

	/* 判断路由器是否绑定了TP-LINK ID */
	function bindTpId()
	{
		var reqData = {'cloud_config':{'name':['device_status','bind']},'method':'get'};

		callAjax(reqData, function(result){
			if (0 == parseInt(result.error_code)) {
				var bindStatus = result.cloud_config.device_status.bind_status;

				if (1 == parseInt(bindStatus)){ /* 绑定了TP-LINK ID，请求域名列表 */
					getDutNumFromSer(function() {
					tpddnsListFromSer(function() {
						showPage('tpddns_list_content');
						$('#refresh_list').removeClass('hidden');
						fillTpddnsList();
						isOverNum(routerNum);
					}, function(){
						showPage('tpddnsLoadFailDiv');
					});
					}, function(){
						showPage('tpddnsLoadFailDiv');
					});
				} else {
					showPage('unbind_tplinkId');
				}
			} else {
				showPage('tpddnsLoadFailDiv');
			}
		});
	}

	/* 让路由器向服务器请求域名列表 */
	function tpddnsListFromSer(callBack, failFun) {
		var data = {'method':'do', 'ddns':{'get_domain_list':null}};

        callAjax(data, function(result){
			if (0 == parseInt(result.error_code)) {
				tpddnsListVerify(callBack, failFun);
			} else {
				typeof failFun == "function" && failFun();
			}
		});
    }

	/* 域名列表查询之状态轮询 */
	function tpddnsListVerify(callBack, failFun)
	{
		var data = {'method':'get', 'ddns':{'name':'get_domain_list_status'}};

		clearTimeout(listTimeout);

		callAjax(data, function(result){
			if (0 == parseInt(result.error_code)) {
				switch(parseInt(result.ddns.get_domain_list_status.status))
				{
				case statusCode['Idle']:
				case statusCode['Prepare']:
				case statusCode['Trying']:
					listTimeout = setTimeout(function(){tpddnsListVerify(callBack, failFun);}, 1000);
					break;
				case statusCode['Success']:
					getTpddnsList(callBack, failFun);
					return true;
				case statusCode['Failed']:
				case statusCode['Timeout']:
				case statusCode['Max']:
				default:
					typeof failFun == "function" && failFun();
					break;
				}
				return false;
			} else {
				typeof failFun == "function" && failFun();
			}
		});
	}

	/* 获取域名列表 */
	function getTpddnsList(callBack, failFun) {
		var data = {'method':'get', 'ddns':{'table':'ddns_list'}};
		var len = 0;
		var i = 0;

		callAjax(data, function(result){
			if (0 == parseInt(result.error_code)) {
				tpddnsList = result.ddns.ddns_list;
				len = tpddnsList.length;
				bindTpddnsStatus = false;

				for (var i = 0; i < len; i++) {
					for(var key in tpddnsList[i]) {
						if (1 == parseInt(tpddnsList[i][key]['is_cur_host'])) {
							bindTpddnsStatus = true;
							bindTpddnsName = tpddnsList[i][key]['domain'];
							$('#tpddns_login_info').text('域名信息：已登录' + bindTpddnsName + firDomain);
							break;
						}
					}
				}

				typeof callBack == 'function' && callBack();
			} else {
				typeof failFun == "function" && failFun();
			}
		});
	}

	/* 排序 */
	function sortList() {
		var curHost, loginList = [], idleList = [];
		var tempVal1 = '', tempVal2 = '';

		for (var index in tpddnsList){
			for (var key in tpddnsList[index]){
				if (tpddnsList[index][key]["is_cur_host"] == 1){
					curHost = tpddnsList[index];
				} else if (tpddnsList[index][key]["status"] == 1){
					loginList.push(tpddnsList[index]);
				} else {
					idleList.push(tpddnsList[index]);
				}
			}
		}

		loginList.sort(function (a, b){
			for (var key in a){
				tempVal1 = a[key];
			}
			for (var key in b){
				tempVal2 = b[key];
			}
			return tempVal1["domain"].localeCompare(tempVal2["domain"]);
		});

		idleList.sort(function (a, b){
			for (var key in a){
				tempVal1 = a[key];
			}
			for (var key in b){
				tempVal2 = b[key];
			}
			return tempVal1["domain"].localeCompare(tempVal2["domain"]);
		});

		tpddnsList.length = 0;
		if (null != curHost){
			tpddnsList.push(curHost);
		}
		for (var index in idleList){
			tpddnsList.push(idleList[index]);
		}
		for (var index in loginList){
			tpddnsList.push(loginList[index]);
		}
	}

	/* 创建新域名 */
	function createTpddns(tpddnsName, firTpddns, callBack, obj)
	{
		var data = {'method':'do', 'ddns':{'register':{'domain':tpddnsName, 'suffix':firTpddns}}};

		callAjax(data, function(result){
			if (0 === parseInt(result[ERR_CODE])) {/* 路由器成功接收到信息 */
				createVerify(callBack, obj); /* 状态轮询 */
			} else {
				errHandle(parseInt(result[ERR_CODE]), obj);//TODO
			}
		});
	}

	/* 创建域名状态轮询 */
	function createVerify(callBack, obj) {
		var data = {'method':'get', 'ddns':{'name':'register_status'}};
		var errCode = 0, status = 0;
		clearTimeout(crtTimeout);

		callAjax(data, function(result){
			if (0 == parseInt(result[ERR_CODE]))
			{
				status = parseInt(result.ddns.register_status.status);
				errCode = parseInt(result.ddns.register_status.error_code);
				switch(status)
				{
				case statusCode['Idle']:
				case statusCode['Prepare']:
				case statusCode['Trying']:
					crtTimeout = setTimeout(function(){createVerify(callBack, obj)}, 1000);
					break;
				case statusCode['Success']:
					typeof callBack == 'function' && callBack();
					return true;
				case statusCode['Failed']:
				case statusCode['Timeout']:
				case statusCode['Max']:
				default:
					errHandle(errCode, obj);
					break;
				}
				return false;
			}
			else
			{
				errHandle(parseInt(result[ERR_CODE]), obj);//TODO
			}
		});
	}

	/* 路由器绑定域名 */
	function bindTpddns(tpddnsName, sign, callBack)
	{
		var data = {};

		if (undefined == sign)
		{
			sign = 0;
		}
		data = {'method':'do', 'ddns':{'bind':{'domain':tpddnsName, 'force':sign}}};

		callAjax(data, function(result){
			if (ENONE == parseInt(result[ERR_CODE]))
			{
				bindVerify(tpddnsName, sign, callBack);
			}
			else
			{
				showDouBtn(l('error_login'), l('logining_tpddns'), function(){bindTpddns(tpddnsName, sign, callBack)});
			}
		});
	}

	/* 绑定域名状态查询 */
	function bindVerify(tpddnsName, sign, callBack)
	{
		var data = {'method':'get', 'ddns':{'name':'bind_status'}};
		var errCode = 0, status = 0;
		clearTimeout(bindTimeout);

		callAjax(data, function(result){
			if (ENONE == parseInt(result[ERR_CODE]))
			{
				errCode = parseInt(result['ddns']['bind_status'][ERR_CODE]);
				switch(parseInt(result['ddns']['bind_status']['status']))
				{
				case statusCode['Idle']:
				case statusCode['Prepare']:
				case statusCode['Trying']:
					bindTimeout = setTimeout(function(){bindVerify(tpddnsName, sign, callBack);}, 1000);
					break;
				case statusCode['Success']:
					typeof callBack == 'function' && callBack();
					return true;
				case statusCode['Failed']:
				case statusCode['Timeout']:
				case statusCode['Max']:
				default:
					showDouBtn(l('error_login'), l('logining_tpddns'), function(){bindTpddns(tpddnsName, sign, callBack)});
					break;
				}
				return false;
			}
			else
			{
				showDouBtn(l('error_login'), l('logining_tpddns'), function(){bindTpddns(tpddnsName, sign, callBack)});
			}
		});
	}

	/* 路由器解除域名绑定 */
	function unbindTpddns(tpddnsName, callBack)
	{
		var data = {'method':'do', 'ddns':{'unbind':{'domain':tpddnsName}}};

		callAjax(data, function(result){
			if (ENONE == parseInt(result[ERR_CODE]))
			{
				unbindVerify(tpddnsName, callBack);
			}
			else
			{
				showDouBtn(l('error_logout'), l('logouting_tpddns'), function(){unbindTpddns(tpddnsName, callBack);});
			}
		});
	}

	/* 解除域名绑定状态查询 */
	function unbindVerify(tpddnsName, callBack)
	{
		var data = {'method':'get', 'ddns':{'name':'unbind_status'}};

		clearTimeout(unbindTimeout);

		callAjax(data, function(result){
			if (ENONE == parseInt(result[ERR_CODE]))
			{
				switch(parseInt(result['ddns']['unbind_status']['status']))
				{
				case statusCode['Idle']:
				case statusCode['Prepare']:
				case statusCode['Trying']:
					unbindTimeout = setTimeout(function(){unbindVerify(tpddnsName, callBack);}, 1000);
					break;
				case statusCode['Success']:
					typeof callBack == 'function' && callBack();
					return true;
				case statusCode['Failed']:
				case statusCode['Timeout']:
				case statusCode['Max']:
				default:
					showDouBtn(l('error_logout'), l('logouting_tpddns'), function(){unbindTpddns(tpddnsName, callBack);});
					break;
				}
				return false;
			}
			else
			{
				showDouBtn(l('error_logout'), l('logouting_tpddns'), function(){unbindTpddns(tpddnsName, callBack);});
			}
		});
	}

	/* 获取TP-LINK ID绑定路由器个数 */
	function getDutNumFromSer(callBack, failFun)
	{
		var data = {'method':'do', 'ddns':{'get_device_num':{'category':''}}};

		callAjax(data, function(result){
			if (ENONE == parseInt(result[ERR_CODE])){
				getDutNumVerify(callBack, failFun);
			} else {
				typeof failFun == "function" && failFun();
			}
		});
	}

	/* 获取TP-LINK ID绑定路由器个数状态轮询 */
	function getDutNumVerify(callBack, failFun)
	{
		var status = 0, errCode = 0;
		var data = {'method':'get', 'ddns':{'name':'get_device_num_status'}};

		clearTimeout(getNumTimeout);

		callAjax(data, function(result){
			if (ENONE == parseInt(result[ERR_CODE]))
			{
				status = parseInt(result.ddns.get_device_num_status.status);
				errCode = parseInt(result.ddns.get_device_num_status.error_code);

				switch(status)
				{
				case statusCode['Idle']:
				case statusCode['Prepare']:
				case statusCode['Trying']:
					getNumTimeout = setTimeout(function(){getDutNumVerify(callBack, failFun);}, 1000);
					break;
				case statusCode['Success']:
					getDutNum(callBack, failFun);
					return true;
				case statusCode['Failed']:
				case statusCode['Timeout']:
				case statusCode['Max']:
				default:
					typeof failFun == "function" && failFun();
					break;
				}
				return false;
			}
			else
			{
				typeof failFun == "function" && failFun();
			}
		});
	}

	/* 获取TP-LINK ID绑定的路由器个数 */
	function getDutNum(callBack, failFun)
	{
		var data = {'method':'get', 'ddns':{'name':'bind_number'}};

		callAjax(data, function(result){
			if (ENONE == parseInt(result[ERR_CODE])){
				routerNum = parseInt(result.ddns.bind_number.device_num);
				typeof callBack == "function" && callBack();
			} else {
				typeof failFun == "function" && failFun();
			}
		});
	}

	/* 判断是否可以再创建域名 */
	function isOverNum(dutNum) {
		var domainNum = tpddnsList.length;

		$('#add_tpddns_btn').unbind();
		dutNum = dutNum > 32 ? 32 : dutNum;
		if (dutNum > domainNum) {
			$('#add_tpddns_btn').css({'color':'#117ff8 !important', 'opacity':'1'});
			$('#add_tpddns_btn').click(function(){
				showCrtTpddnsDiv();
			});
		} else {
			$('#add_tpddns_btn').css({'color':'#999999 !important', 'opacity':'0.5'});
			$('#add_tpddns_btn').click(function(){
				return;
			});
		}
	}

	/* 填充每一条列表条目 */
	function appendTpddnsToList(domainName, mac, isHost, device, status, key){
		var userStatus = '';
		var tpddnsTable = {};
		var showMac = false;

		if (0 == parseInt(status)) {
			userStatus = '未使用';
			showMac = false;
		} else if (1 == parseInt(isHost)){
			userStatus = '已在当前路由器上登录';
			showMac = true;
		} else {
			userStatus = '已在' + device + '上登录';
			showMac = true;
		}

		tpddnsTable = {'domainId':key, 'domainName':domainName + firDomain, 'loginStatus':userStatus, 'mac':'MAC:' + mac, 'status': showMac};

		$('#tpddns_list').render('tpddns_list_template', tpddnsTable).trigger('create');

		if (true == bindTpddnsStatus && 1 == parseInt(isHost)) /*路由器绑定了当前域名*/
		{
			$('#' + key + '_btn').text(l('ddns_logout_text'));
			$('#' + key + '_btn').click(function() {
				loading(l('logouting_tpddns'), false);
				unbindTpddns(domainName, function(){
					tpddnsListFromSer(function(){
						fillTpddnsList();
						$('#tpddns_login_info').text('');
						dismissLoading();
					});
				});
			});
		} else if (true == bindTpddnsStatus && !showMac) { /*路由器绑定了域名，但不是当前域名，且当前域名未被使用*/
			$('#' + key + '_btn').addClass('hidden');
		} else { /*路由器没有绑定域名*/
			if (1 == parseInt(status)){ /*域名绑定了其他设备*/
				$('#' + key + '_btn').removeClass('hidden');
				$('#' + key + '_btn').text(l('ddns_force_bind_text'));
				$('#' + key + '_btn').click(function() {
					loading(l('logining_tpddns'), false);
					bindTpddns(domainName, '1', function(){
						tpddnsListFromSer(function(){
							fillTpddnsList();
							dismissLoading();
						});
					});
				});
			} else {
				$('#' + key + '_btn').removeClass('hidden');
				$('#' + key + '_btn').text(l('ddns_login_text'));
				$('#' + key + '_btn').click(function() {
					loading(l('logining_tpddns'), false);
					bindTpddns(domainName, undefined, function(){
						tpddnsListFromSer(function(){
							fillTpddnsList();
							dismissLoading();
						});
					});
				});
			}
		}
	}

	/* 填充整个列表 */
	function fillTpddnsList(){
		var listNum = tpddnsList.length;
		var domain = '', status = '0', mac = '00-00-00-00-00-00', deviceName = '', isHost = '0';

		$('#tpddns_list').replaceText('');
		sortList();

		if (listNum > 0){
			for (var i = 0; i < listNum; i++) {
				for(var key in tpddnsList[i]) {
					domain = tpddnsList[i][key]['domain'];
					status = tpddnsList[i][key]['status'];
					mac = tpddnsList[i][key]['mac'];
					deviceName = decodeURIComponent(tpddnsList[i][key]['device']);
					isHost = tpddnsList[i][key]['is_cur_host'];
					appendTpddnsToList(domain, mac, isHost, deviceName, status, i);
				}
			}
		}
	}

	/* 检测tpddns的合法性 */
	function checkDdns(tpddnsName, errTpddnsNote) {
		var len = tpddnsName.length;
		var result = false;

		if (0 == len){
			crtTpddnsFailTip = l('error_crt_blank');
			return false;
		}

		if (63 < len){
			crtTpddnsFailTip = errStr.TPDDNSInvLen;
			return false;
		}

		if ((0 == tpddnsName.indexOf('-')) || (len -1 == tpddnsName.lastIndexOf('-'))){
			crtTpddnsFailTip = errStr.TPDDNSInvLink;
			return false;
		}

		result = /^[a-zA-Z0-9-]{0,63}$/gi.test(tpddnsName);
		if (false == result){
			crtTpddnsFailTip = errStr.TPDDNSInvLetter;
			return false;
		}

		return true;
	}

	/* 弹出创建域名框 */
	function showCrtTpddnsDiv()
	{
		var EXTRAINPUT = '<div id="dialog_key_div">'+
                             '<input type="text" id="dialog_key_input" maxlength="63" placeholder="' + l('crt_tip') + '">' + '<span for="dialog_key_input" id="sufName" class="">' + l('suffix') + '</span>'+
                         '</div>' +
						 '<div id="dialog_key_valid_div" style="visibility:hidden;">' +
                             '<img id="red_sign" src="../webcore/images/red-sign.png"/>'+
                             '<span id="dialog_key_valid_span" role="message"></span>'+
                         '</div>';
		dialog({
			content:l('crt_new_tpddns'),
			extrainput:EXTRAINPUT,
			bluesign:true,
			close:false,
			buttongroup:{
				left:l('cancel'),
				right:l('ok')
			}
		}, function(answer) {
			if (answer) {
				var key = $('#dialog_key_input').val();

				//检查tpddns合法性
				if (false == checkDdns(key, crtTpddnsFailTip)) {
					$('#dialog_key_valid_span').text(crtTpddnsFailTip);
					$('#dialog_key_valid_div').css({'visibility':'visible'});
					return false;
				}
				loading(l('crting_tpddns'), false);
				createTpddns(key, firDomain, function(){
					var $dialog = $('#dialog');

					if ($dialog.length) {
						$dialog.remove();
					}
					dismissLoading();
					tpddnsListFromSer(function(){
						fillTpddnsList();
						isOverNum(routerNum);
					});
				}, 'dialog_key_valid_div');

				return false;
			}
		});
	}

	/* 跳转到TP-LINK ID页面 */
	function jumpToRegPage(jumpPage) {
		var data = {'method':'do_app', 'app':{'jump_to_app':jumpPage}};
		loading(l('jumping'), false);
		callAjax(data, function(result){
			dismissLoading();
			if (0 != parseInt(result.error_code)) {
				dialog({content:l('request_fail'),
					close:false,
					buttongroup:{
						left:l('cancel'),
						right:l('again')
					}}, function(answer){
						if (answer) {
							jumpToRegPage(jumpPage);
						}
					}
				);
			}
		});
	}

	/* 刷新列表 */
	function refershFun() {
		getDutNumFromSer(function() {
		tpddnsListFromSer(function(){
			fillTpddnsList();
			dismissLoading();
			isOverNum(routerNum);
		}, function(){
			showDouBtn(l('error_refersh'), l('refreshing'), function(){
				refershFun();
			});
		});
			}, function() {
				showDouBtn(l('error_refersh'), l('refreshing'), function(){
					refershFun();
			});
		});
	}

	/*
	   花生壳域名服务商
	*/
	function returnToMainPage() {
        getPhddnsInfo();
    }

    function getPhddnsInfo() {
        $('#login_div').removeClass('hidden');
        $('#success_div').addClass('hidden');

        var data = {'method' : 'get', 'ddns' : {'name' : 'phddns'}};
        var autoLogin, userName, passWord, tmp;

        callAjax(data, function(res) {
			if (res.error_code !== 0) {
				dialog({'content' : l('error' + res.error_code), 'close' : true}, null);
				return;
			}

                tmp = res.ddns.phddns;
                autoLogin = tmp.auto_login;
                userName  = tmp.username || "";
                passWord  = tmp.password || "";

			if (autoLogin === "1") {
				$('#ddns_login_type').val('auto');
				$('#ddns_login_type').replaceText(l('ddns_auto_login_text'));
			} else {
				$('#ddns_login_type').val('manual');
				$('#ddns_login_type').replaceText(l('ddns_manual_login_text'));
			}

                $('#ddns_username').val(decodeURIComponent(userName));
                $('#ddns_password').val(decodeURIComponent(passWord));

			startTimerToCheckDdnsStatus();
		});
    }

    function ddnsInitDataCallback(result) {
        if (result.error_code !== 0) {
            dialog({'content' : l('error' + result.error_code), 'close' : true}, null);
            return;
        }

        var status = result.ddns.ddns_status.status;
        if (status === DDNS_STATE_UP) { // 已登录状态，跳转到登录成功界面
			phddnsStatus = true;
            jumpToSuccessPage(result);
        } else if(status === DDNS_STATE_STOP || status === INVALID_URL || status === AUTH_FAIL){ // 未登录状态，获取ddns配置信息，并显示主页面
            getPhddnsInfo();
        } else { // status === DDNS_STATE_READY || status === CONNECTING_SERVER
            // 定时获取ddns状态
            loading(l('ddns_connecting'), true, exitConnecting);
            startTimerToCheckDdnsStatus();
            $('#login_div').removeClass('hidden');
            $('#success_div').addClass('hidden');
        }
    }

    function exitChecking() {
		clearInterval(gTimer);
        logoutDdns();
    }

    function exitConnecting() {
        logoutDdns();
    }

    function jumpToSuccessPage(result) {
        var status = result.ddns.ddns_status.status;
        var serviceType = result.ddns.ddns_status.srv_type;
        var domainNums = result.ddns.ddns_status.domain_num;
        var domains = result.ddns.ddns_status.domains;

        var autoLogin;

        var data = {'method' : 'get', 'ddns' : {'name' : 'phddns'}};
        callAjax(data, function(res) {
            if (res.error_code !== 0) {
                dialog({'content' : l('error' + res.error_code), 'close' : true}, null);
                return;
            }
            autoLogin = res.ddns.phddns.auto_login;
            if (autoLogin === '1') {
                $('#ddns_link_type').text(l('ddns_auto_login_text'));
            } else {
                $('#ddns_link_type').text(l('ddns_manual_login_text'));
            }
            switch(serviceType) {
                case SERVICE_TYPE_NORMAL:
                    $('#ddns_service_type').text(l('ddns_norm_user'));
                    break;
                case SERVICE_TYPE_PRO:
                    $('#ddns_service_type').text(l('ddns_pro_user'));
                    break;
                case SERVICE_TYPE_BUS:
                    $('#ddns_service_type').text(l('ddns_bus_user'));
                    break;
                case SERVICE_TYPE_FLAGSHIP:
                    $('#ddns_service_type').text(l('ddns_flagship_user'));
                    break;
                default:
                    $('#ddns_service_type').text(l('ddns_none_user'));
                    break;
            }


            var user = {'name' : []};
            $('#ddns_domain').empty();
            for(var i = 0; i < domainNums; i++) {
                user.name.push({'domain_prompt' : i === 0 ? l('ddns_domain_name_text') : '', 'domain_name' : domains[i]});
            }
            $('#ddns_domain').render('ddns_domain_template', user).trigger('create');

            $('#login_div').addClass('hidden');
            $('#success_div').removeClass('hidden');
            startTimerToCheckDdnsStatus();
        });

    }

    function startTimerToCheckDdnsStatus() {
        var data = {'method' : 'get', 'ddns' : {'name' : 'ddns_status'}};
        var first = true;
        clearInterval(gCheckTimer);
        gCheckTimer = setInterval(function() {
			callAjax(data, function(result) {
                            if(result.error_code === 0) {
                                switch(result.ddns.ddns_status.status) {
					case DDNS_STATE_UP :
						if(false == phddnsStatus) {
							phddnsStatus = true;
							dismissLoading();
							clearInterval(gTimer);
							jumpToSuccessPage(result);
						}
						break;
					case DDNS_STATE_READY:
					case CONNECTING_SERVER:
					case DDNS_STATE_STOP:
					case INVALID_URL:
					case AUTH_FAIL:
					default:
						if (true == phddnsStatus){
							phddnsStatus = false;
							clearInterval(gCheckTimer);
							returnToMainPage();
						}
						break;
					}
				}
			});
		}, 2000);
    }

    function relogin() {
        dialog({'content' : l('error_connect'), 'buttongroup' : {'left': l('back'), 'right' : l('again')}}, function(answer) {
            if (answer) {
                clickLoginBtn();
            }
        });
    }

    function getCNStrLen(str) {
        return str.replace(/[^\x00-\xFF]/g, "xxx").length;	// SLP采用UTF-8编码
    }

    function chkPswVal(szValue) {
        return (/^[\x21-\x7e\s]+$/.test(szValue));
    }

    function clickLoginBtn() {
        var userName = $('#ddns_username').val();
        var password = $('#ddns_password').val();
        var loginType = $('#ddns_login_type').val();
        var autoLogin = loginType === 'auto' ? "1" : "0";
        var data;

        if (MAX_USERNAME_LEN < getCNStrLen(userName)) {
            dialog({'content' : l('error_username_length'), 'close' : true}, null);
            return;
        }

        if ("" !== password && false === chkPswVal(password)) {
            dialog({'content' : l('error_password_invalid'), 'close' : true}, null);
            return;
        }

                // show connection dialog todo
                loading(l('ddns_connecting'), true, exitConnecting);

                userName = encodeURIComponent(userName);
                password = encodeURIComponent(password);

        data = {'method':'set', 'ddns': {'phddns' : {'username' : userName, 'password' : password, 'auto_login' : autoLogin}}};
                callAjax(data, function(result) {
                    if (result.error_code === 0) {
                        data = {'method' : 'do', 'ddns' : {'login' : null}};
                        callAjax(data, function(result) {
							if (result.error_code === 0) {
                        setTimerToGetDdnsStatus();
							} else {
								dismissLoading();
								relogin();
							}
						});
                    } else {
                        dismissLoading();
						dialog({
							content:l('error' + result.error_code),
							close:false,
							buttongroup:{
								left:l('cancel'),
								right:l('again')
							}
						}, function(answer) {
							if (answer) {
								clickLoginBtn();
							}
						});
                    }
                });
    }

    function setTimerToGetDdnsStatus() {
        var data = {'method' : 'get', 'ddns' : {'name' : 'ddns_status'}};
        clearInterval(gTimer);
        gTimer = setInterval(function() {
			callAjax(data, function(result) {
				if(result.error_code === 0) {
                                switch(result.ddns.ddns_status.status) {
					case DDNS_STATE_READY:
					case CONNECTING_SERVER:
						loading(l('ddns_connecting'), true, exitChecking);
						break;

					case DDNS_STATE_UP :  // login success
						phddnsStatus = true;
						dismissLoading();
						clearInterval(gTimer);
						jumpToSuccessPage(result);
						break;

					case DDNS_STATE_STOP:
					case INVALID_URL:
					case AUTH_FAIL:
					default:
						dismissLoading();
						clearInterval(gTimer);
                                        relogin();
						break;
					}
				} else {
					dismissLoading();
					clearInterval(gTimer);
					dialog({'content' : l('error' + result.error_code), 'close' : true}, null);
				}
			});
		}, 2000);
    }

    function clickChooseLoginTypeBtn() {
        if($('#ddns_login_type').val() === 'auto') {
            $('#ddns_auto_login').attr('checked', true);
        } else {
            $('#ddns_manual_login').attr('checked', true);
        }
    }

    function setLoginText(val) {
        if(val === 'auto') {
            $('#ddns_login_type').val(val);
            $('#ddns_login_type').replaceText(l('ddns_auto_login_text'));
        } else {
            $('#ddns_login_type').val('manual');
            $('#ddns_login_type').replaceText(l('ddns_manual_login_text'));
        }
    }

    function logoutDdns() {
        var data = {'method' : 'do', 'ddns' : {'logout' : null}};
        callAjax(data, function(result) {
			if(result.error_code === 0) {
				clearInterval(gCheckTimer);
				returnToMainPage();
			} else {
			   dialog({'content' : l('error_logout'), 'close' : true}, null);
			}
		});
    }

    $(function(){
        $('#ddns_login').click(function(){
            clickLoginBtn();
        });

        $('#ddns_login_type').click(function(){
            clickChooseLoginTypeBtn();
        });

        $('#ddns_login_type_back').click(function() {
            $('input[name="loginType"]').each(function() {
                if(true === $(this).is(':checked')) {
                    setLoginText($(this).val());
                }
            });
            $.mobile.changePage('#ddns_main_page');
        });

        $('input[name="loginType"]').click(function() {
            setLoginText($(this).val());
            $.mobile.changePage('#ddns_main_page');
        });

        $('#ddns_logout').click(function() {
            logoutDdns();
        });

        $('#ddns_back').click(function() {
            clearInterval(gCheckTimer);
			clearInterval(gTimer);
            plugin_quit();
        });

		/* 重试 */
		$('#tpddnsLoadFailDiv').click(function(){
			reconnect();
		});

		/* 登录TP-LINK ID */
		$('#login_TplinkId').click(function(){
			jumpToRegPage('tplink_id_login');
		});

		/* 注册TP-LINK ID */
		$('#create_TplinkId').click(function(){
			jumpToRegPage('tplink_id_register');
		});

		$('#tpddns_name').focus(function(){
			$('#tpddns_name').css({'text-align':'left !important'});
		});

		$('#tpddns_name').blur(function(){
			$('#tpddns_name').css({'text-align':'right !important'});
		});

		$('#tplink_ddns').click(function(){
			$('#ddns_tplink').attr('checked', true);
			$.mobile.changePage('#tpddns_ser_info_page');
		});

		$('#oray_ddns').click(function(){
			$('#ddns_oray').attr('checked', true);
			$.mobile.changePage('#tpddns_ser_info_page');
		});

		/* 添加域名弹出框 */
		$('#add_tpddns_btn').click(function(){
			showCrtTpddnsDiv();
		});

		/* 域名服务商 */
		$('#ddns_service_back, input[name="serviceType"]').click(function() {
			if (true == $('#ddns_tplink').is(':checked')) {
				clearInterval(gCheckTimer);
				clearInterval(gTimer);
				$.mobile.changePage('#tpddns_load_page');
				connectCloud();
			} else {
				callAjax({'method':'get', 'ddns':{'name':'ddns_status'}}, function(result){
				$.mobile.changePage('#ddns_main_page');
					ddnsInitDataCallback(result);
				});
			}
		});

		/* 刷新列表 */
		$('#refresh_list').click(function(){
			loading(l('refreshing'), false);
			refershFun();
		});
    });
})(jQuery);
