(function($) {
	'use strict';

	var getClockStatus = 0;
	var wlanTimerStatus = 0;
	var wlanRuleList = [];
	var wlanRuleArray = [];
	var ruleNameIdArray = [];
	var gRuleName = '';
	var MAX_NUM = 4;
	var clockStatuTimer = null;

	var data = {
		'method':'get',
		'time_switch':{
			'name':['general', 'clock_success'],
			'table':'time_switch'
		}
	};

	ready(callAjax(data), function(result) {
		if (result.error_code !== 0) {
			dialog({'content':l('error' + result.error_code), 'close':true}, null);
			return;
		}

		wlanTimerStatus = parseInt(result.time_switch.general.enable, 10);
		getClockStatus = parseInt(result.time_switch.clock_success.enable, 10);

		if (0 == getClockStatus && 1 == wlanTimerStatus){
			$('#clock_fail_note').removeClass('hidden');
		}
		else {
			$('#clock_fail_note').addClass('hidden');
		}

		if (0 == wlanTimerStatus){
			$('#wlan_switch').val('off').slider('refresh');
			$("#time_switch_div").addClass("hidden");
		}
		else {
			$('#wlan_switch').val('on').slider('refresh');
			$("#time_switch_div").removeClass("hidden");
		}

		wlanRuleList = result.time_switch.time_switch;
		initWlanRuleList(wlanRuleList);
		numOverLimit();
		getNetTimeStatus();
	});

	/* 轮询网络时间状态 */
	function getNetTimeStatus()
	{

		/* 时间已获取成功，不再轮询时间状态 */
		if (1 == getClockStatus)
		{
			return;
		}

		var data = {
			'method':'get',
			'time_switch':{
				'name':'clock_success'
			}
		};

		callAjax(data, function(result){
			getClockStatus = parseInt(result.time_switch.clock_success.enable, 10);

			if (0 == getClockStatus && 1 == wlanTimerStatus){
				$('#clock_fail_note').removeClass('hidden');
			}
			else {
				$('#clock_fail_note').addClass('hidden');
			}
		});

		clockStatuTimer = setTimeout(function(){
			clearTimeout(clockStatuTimer);
			getNetTimeStatus();
		}, 2000);
	}

	/* 规则条目限制：当规则达到最大值时，添加按钮置灰 */
	function numOverLimit()
	{
		if (wlanRuleArray.length >= MAX_NUM)
		{
			$('#time_switch_div a').attr("disabled", true);
		}
		else
		{
			$('#time_switch_div a').attr("disabled", false);
		}
	}

	/* 页面中添加规则条目至规则列表中 */
	function appendWlanRule(rule) {
		var ruleList = {'list':[]};
		var day = '';

		if (rule.mon === '1') {
			day += l('week_mon') + " ";
		}
		if (rule.tue === '1') {
			day += l('week_tue') + " ";
		}
		if (rule.wed === '1') {
			day += l('week_wed') + " ";
		}
		if (rule.thu === '1') {
			day += l('week_thu') + " ";
		}
		if (rule.fri === '1') {
			day += l('week_fri') + " ";
		}
		if (rule.sat === '1') {
			day += l('week_sat') + " ";
		}
		if (rule.sun === '1') {
			day += l('week_sun') + " ";
		}

		var time = decodeURIComponent(rule.start_time) + l('wlan_off_timer') + " / "
			 + decodeURIComponent(rule.end_time) + l('wlan_on_timer');
		var ruleDes = decodeURIComponent(rule.name);

		ruleList.list.push({
			'secName':rule.secName,
			'name':ruleDes,
			'time':time,
			'day':day
		});

		render('wlan_rule_list_template', ruleList, addNewRuleBefore);
		//$('#wlan_rule_list').render('wlan_rule_list_template', ruleList).trigger('create');
	}

	function addNewRuleBefore(htmlContent)
	{
		$('#wlan_rule_list').prepend(htmlContent);
	}

	function initWlanRuleList(ruleList) {
		$('#wlan_rule_list').empty();

		for (var i = 0; i < ruleList.length; i++) {
			for (var key in ruleList[i]) {
				var rule = ruleList[i][key];
				rule.secName = key; /* 获取规则属性名 */
				wlanRuleArray.push(rule); /* 重新将规则组成一个数组 */
				ruleNameIdArray.push(getIdFromName(rule.secName)); /* 获取规则序号：1、2、3、4 */
				appendWlanRule(rule);
			}
		}
	}

	/* 初始化添加规则页面 */
	function restorePageSchedule() {
		gRuleName = '';
		$('#wlan_off_time_input').val('');
		$('#wlan_on_time_input').val('');
		$('#wlan_time_des').val('');
		$('input[name="wlan_time_day_select"]').prop('checked', true).checkboxradio().checkboxradio('refresh');
		showDaySelect();
	}

	function addRule(rule) {
		var id = findValidNameId();
		var name = 'time_switch_' + id;
		rule.secName = name;

		var data = {
			'method':'add',
			'time_switch':{
				'name':rule.secName,
				'table':'time_switch',
				'para':{
					'name':rule.name,
					'mon':rule.mon,
					'tue':rule.tue,
					'wed':rule.wed,
					'thu':rule.thu,
					'fri':rule.fri,
					'sat':rule.sat,
					'sun':rule.sun,
					'start_time':rule.start_time,
					'end_time':rule.end_time,
				}
			}
		};

		callAjax(data, function(result) {
			if (result.error_code !== 0) {
				dialog({'content':l('error' + result.error_code), 'close':true}, null);
				return;
			}

			wlanRuleArray.push(rule);
			ruleNameIdArray.push(id);
			appendWlanRule(rule);
			numOverLimit();
		});
	}

	function modifyRule(rule) {
		var index = 0;
		if ((index = ruleIndexOf(rule, wlanRuleArray)) !== -1) {
			var data = {'method':'set', 'time_switch':{}};
			data.time_switch[rule.secName] = {
				'name':rule.name,
				'mon':rule.mon,
				'tue':rule.tue,
				'wed':rule.wed,
				'thu':rule.thu,
				'fri':rule.fri,
				'sat':rule.sat,
				'sun':rule.sun,
				'start_time':rule.start_time,
				'end_time':rule.end_time,
			};

			callAjax(data, function(result) {
				if (result.error_code !== 0) {
					dialog({'content':l('error' + result.error_code), 'close':true}, null);
					return;
				}

				wlanRuleArray[index].name = rule.name;
				wlanRuleArray[index].start_time = rule.start_time;
				wlanRuleArray[index].end_time = rule.end_time;
				wlanRuleArray[index].mon = rule.mon;
				wlanRuleArray[index].tue = rule.tue;
				wlanRuleArray[index].wed = rule.wed;
				wlanRuleArray[index].thu = rule.thu;
				wlanRuleArray[index].fri = rule.fri;
				wlanRuleArray[index].sat = rule.sat;
				wlanRuleArray[index].sun = rule.sun;

				refreshRuleListItem(rule);
			});
		}
	}

	function delRule(rule) {
		var index = 0;

		if ((index = ruleIndexOf(rule, wlanRuleArray)) !== -1) {
			var data = {
				'method':'delete',
				'time_switch':{
					'name':rule.secName
				}
			};

			callAjax(data, function(result) {
				if (result.error_code !== 0) {
					dialog({'content':l('error' + result.error_code), 'close':true}, null);
					return;
				}

				wlanRuleArray.splice(index, 1);
				numOverLimit();

				var id = getIdFromName(rule.secName);
				if ((index = idIndexOf(id, ruleNameIdArray)) !== -1) {
					ruleNameIdArray.splice(index, 1);
				}

				if (0 == wlanRuleArray.length) {
					data = {'method':'set', 'time_switch':{'general':{'enable':0}}};

					callAjax(data, function(result) {
						if (result.error_code !== 0) {
							return;
						}

						$('#wlan_switch').val('off').slider('refresh');
						$("#time_switch_div").addClass("hidden");
						$('#clock_fail_note').addClass('hidden');
						wlanTimerStatus = 0;
					});
				}

				dialog({'content':l('delete_success'), 'close':true}, null);
			});
		}
	}

	function wlanRuleListItemClick(obj) {
		var rule = findRuleByName(obj.children('b').text());
		if (rule === null) {
			return;
		}

		//标志编辑的是哪条规则
		gRuleName = rule.secName;

		//初始化规则编辑页面
		$('#wlan_time_des').val(decodeURIComponent(rule.name));
		$('#wlan_off_time_input').val(decodeURIComponent(rule.start_time));
		$('#wlan_on_time_input').val(decodeURIComponent(rule.end_time));

		var val = false;
		var weekArr = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'];

		for (var i = 0; i < weekArr.length; i++) {
			if (rule[weekArr[i]] === '1') {
				val = true;
			}
			else {
				val = false;
			}

			var str = '#wlan_time_' + weekArr[i];
			$(str).prop('checked', val).checkboxradio().checkboxradio('refresh');
		}

		showDaySelect();
		$.mobile.changePage('#wlan_page_schedule');
	}

	function refreshRuleListItem(rule) {
		$('#wlan_rule_list').children('li').each(function() {
			if ($(this).children('div').children('b').text() === rule.secName) {
				var day = '';
				if (rule.mon === '1') {
					day += l('week_mon') + " ";
				}
				if (rule.tue === '1') {
					day += l('week_tue') + " ";
				}
				if (rule.wed === '1') {
					day += l('week_wed') + " ";
				}
				if (rule.thu === '1') {
					day += l('week_thu') + " ";
				}
				if (rule.fri === '1') {
					day += l('week_fri') + " ";
				}
				if (rule.sat === '1') {
					day += l('week_sat') + " ";
				}
				if (rule.sun === '1') {
					day += l('week_sun') + " ";
				}

				var time = decodeURIComponent(rule.start_time) + l('wlan_off_timer')
					 + decodeURIComponent(rule.end_time) + l('wlan_on_timer');
				var des = decodeURIComponent(rule.name);

				$(this).children('div').children('span').eq(0).text(time);
				$(this).children('div').children('span').eq(1).text(des);
				$(this).children('div').children('span').eq(2).text(day);
			}
		});
	}

	function wlanScheduleSave() {
		var closeTime = $('#wlan_off_time_input').val();
		var openTime  = $('#wlan_on_time_input').val();
		var wlanDes = $('#wlan_time_des').val();

		if (wlanDes === '')
		{
			dialog({
				content:l('schedule_name_empty'),
				close:true,
			}, null);
			return;
		}

		//检查关闭时间是否为空
		if (closeTime === '') {
			dialog({
				content:l('wlan_schedule_off_time_empty_tip'),
				close:true,
			}, null);
			return;
		}

		//检查开启时间是否为空
		if (openTime === '') {
			dialog({
				content:l('wlan_schedule_on_time_empty_tip'),
				close:true,
			}, null);
			return;
		}

		//检查时间格式是否合法
		if ((!wlanTimeValid(closeTime)) || (!wlanTimeValid(openTime))) {
			dialog({
				content:l('wlan_time_invalid_tip'),
				close:true,
			}, null);
			return;
		}

		//检查开始时间是否早于结束时间
		if (!isTimeBefore(closeTime, openTime)) {
			dialog({
				content:l('wlan_time_start_after_end_tip'),
				close:true,
			}, null);
			return;
		}

		var wlanRule = {};
		wlanRule.end_time = encodeURIComponent(openTime);
		wlanRule.start_time = encodeURIComponent(closeTime);

		wlanRule.mon = '0';
		wlanRule.tue = '0';
		wlanRule.wed = '0';
		wlanRule.thu = '0';
		wlanRule.fri = '0';
		wlanRule.sat = '0';
		wlanRule.sun = '0';

		$('input[name="wlan_time_day_select"]:checked').each(function () {
			switch ($(this).attr('id')) {
				case 'wlan_time_mon':
					wlanRule.mon = '1';
					break;

				case 'wlan_time_tue':
					wlanRule.tue = '1';
					break;

				case 'wlan_time_wed':
					wlanRule.wed = '1';
					break;

				case 'wlan_time_thu':
					wlanRule.thu = '1';
					break;

				case 'wlan_time_fri':
					wlanRule.fri = '1';
					break;

				case 'wlan_time_sat':
					wlanRule.sat = '1';
					break;

				case 'wlan_time_sun':
					wlanRule.sun = '1';
					break;
			}
		});

		//检查重复周期是否为空
		if ((wlanRule.mon === '0')
			&& (wlanRule.tue === '0')
			&& (wlanRule.wed === '0')
			&& (wlanRule.thu === '0')
			&& (wlanRule.fri === '0')
			&& (wlanRule.sat === '0')
			&& (wlanRule.sun === '0')) {
			dialog({
				content:l('wlan_schedule_day_empty_tip'),
				close:true,
			}, null);
			return;
		}

		for (var i = 0;i < wlanRuleArray.length; i++)
		{
			var sameRule = true;
			for (var key in wlanRule)
			{
				if (wlanRule[key] != wlanRuleArray[i][key])
				{
					sameRule = false;
					break;
				}
			}

			if (true == sameRule)
			{
				if (gRuleName === wlanRuleArray[i].secName) {
					/* 比较描述字段：若描述字段相同，则规则没有修改 */
					if (wlanDes == wlanRuleArray[i]["name"]) {
						$.mobile.changePage('#wlan_page_main');
						return;
					}
				}
				else /* 编辑规则条目和其他条目比较 */
				{
					dialog({
						content:l('wlan_schedule_is_exist'),
						close:true,
					}, null);
					return;
				}
			}
		}

		wlanRule.name = encodeURIComponent(wlanDes);

		//根据gRuleName来判断当前是新增规则还是修改现有规则
		if (gRuleName === '') {
			//添加一条新的规则
			addRule(wlanRule);
		}
		else {
			//修改一条现有规则
			wlanRule.secName = gRuleName;
			modifyRule(wlanRule);
		}

		$.mobile.changePage('#wlan_page_main');
	}

	function wlanRuleListItemDelClick(obj) {
		var delTip = l('wlan_rule_del_confirm_tip');

		if (1 == wlanRuleArray.length)
		{
			delTip = l('wlan_rule_del_all_tip');
		}

		dialog({
			content:delTip,
			close:false,
			buttongroup:{
				left:l('cancel'),
				right:l('ok')
			}
		}, function(answer) {
			if (answer) {
				var rule = {};
				rule.secName = obj.prev().children('b').text();
				delRule(rule);
				obj.parent().remove();
			}
		});
	}

	function showDaySelect() {
		var text = '';

		$('input[name="wlan_time_day_select"]:checked').each(function () {
			switch ($(this).attr('id')) {
				case 'wlan_time_mon':
					text += l('week_mon') + ' ';
					break;

				case 'wlan_time_tue':
					text += l('week_tue') + ' ';
					break;

				case 'wlan_time_wed':
					text += l('week_wed') + ' ';
					break;

				case 'wlan_time_thu':
					text += l('week_thu') + ' ';
					break;

				case 'wlan_time_fri':
					text += l('week_fri') + ' ';
					break;

				case 'wlan_time_sat':
					text += l('week_sat') + ' ';
					break;

				case 'wlan_time_sun':
					text += l('week_sun') + ' ';
					break;
			}
		});

		$('#wlan_day_select_tip').text(text);
	}

	/* 时间格式：xx:xx(00:00~23:59) */
	function wlanTimeValid(val) {
		var reg = /^\d{2}:\d{2}$/g;
		if (!reg.test(val)) {
			return false;
		}

		var array = val.split(':');
		var hour = parseInt(array[0], 10);
		var min  = parseInt(array[1], 10);

		if ((hour >= 0) && (hour <= 23) && (min >= 0) && (min <= 59)) {
			return true;
		}
		else {
			return false;
		}
	}

	function isTimeBefore(startTime, endTime) {
		var startArray = startTime.split(':');
		var endArray   = endTime.split(':');

		var startHour  = parseInt(startArray[0], 10);
		var startMin   = parseInt(startArray[1], 10);

		var endHour	= parseInt(endArray[0], 10);
		var endMin	 = parseInt(endArray[1], 10);

		if (startHour < endHour)
		{
			return true;
		}
		else if ((startHour === endHour) && (startMin < endMin)) {
			return true;
		}
		else {
			return false;
		}
	}

	/* 根据secName获取相应的规则条目 */
	function findRuleByName(name) {
		for (var i = 0; i < wlanRuleArray.length; i++) {
			if (wlanRuleArray[i].secName === name) {
				return wlanRuleArray[i];
			}
		}

		return null;
	}

	function ruleIndexOf(rule, array) {
		for (var index = 0; index < array.length; index++) {
			if (rule.secName === array[index].secName) {
				return index;
			}
		}

		return -1;
	}

	function findValidNameId() {
		var id = 0;
		while ($.inArray(id, ruleNameIdArray) !== -1) {
			id++;
		}

		return id;
	}

	function idIndexOf(id, array) {
        for (var index = 0; index < array.length; index++) {
            if (array[index] === id) {
                return index;
            }
        }

        return -1;
    }

	function getIdFromName(str) {
		var startIndex = str.lastIndexOf('_');
		var id = str.substring(startIndex + 1);
		return parseInt(id, 10);
	}

	$(function() {
		$('#wlan_page_main_save').click(function(){
			if ("on" == $("#wlan_switch").val() && 0 == wlanRuleArray.length){
				dialog({
					content:l('can_not_save_no_rule'),
					close:true,
				}, null);
				return;
			}

			var data = {};
			var wlanTmSta = 0;

			if ("on" == $("#wlan_switch").val())
			{
				wlanTmSta = 1;
			}

			if (wlanTimerStatus == wlanTmSta)
			{
				return;
			}

			data = {'method':'set', 'time_switch':{'general':{'enable':wlanTmSta}}};

			callAjax(data, function(result) {
				if (result.error_code !== 0) {
					dialog({'content':l('error' + result.error_code), 'close':true}, null);
					return;
				}

				dialog({'content':l('save_success'), 'close':true}, null);
				wlanTimerStatus = wlanTmSta;
			});
		});

		$('#time_switch_div a').click(function() {
			if (wlanRuleArray.length >= MAX_NUM)
			{
				return;
			}

			restorePageSchedule();
			$.mobile.changePage('#wlan_page_schedule');
		});

		$('#wlan_page_schedule_back').click(function() {
			$.mobile.changePage('#wlan_page_main');
		});

		$('#wlan_page_schedule_save').click(wlanScheduleSave);

		$('#wlan_switch').change(function(){
			if ("off" == $("#wlan_switch").val()){
				$("#time_switch_div").addClass("hidden");
			}
			else {
				$("#time_switch_div").removeClass("hidden");
			}
		});

		$('input[name="wlan_time_day_select"]').change(function() {
			showDaySelect();
		});

		$('#wlan_rule_list').on('click', 'div', function() {
			wlanRuleListItemClick($(this));
		});

		$('#wlan_rule_list').on('click', 'img', function() {
			wlanRuleListItemDelClick($(this));
		});

		var pl = navigator.platform;
		if (pl.indexOf("iPhone") >= 0) {
			$('li input[type="time"]').each(function() {
				$(this).addClass('fix_position');
			});
		}
	});
})(jQuery);
