(function($) {
	'use strict';

	var rebootTimerStatus = 0; /* 定时重启功能是否开启*/
	var getClockStatus = 0;    /* 是否获取到网络时间 */
	var rebootRuleList = [];
	var rebootRuleArray = []; /* 存储规则，其中描述和时间为转码之后的值 */
	var ruleNameIdArray = [];
	var gRuleName = '';
	var MAX_NUM = 4;
	var clockStatuTimer = null;

	var data = {
		'method':'get',
		'reboot_timer':{
			'name':['reboot_timer_status', 'clock_success'],
			'table':'reboot_timer_rule'
		}
	};

	/* 初始化页面：请求开关状态、网络时间状态和时间规则 */
	ready(callAjax(data), function(result) {
		if (result.error_code !== 0) {
			dialog({'content':l('error' + result.error_code), 'close':true}, null);
			return;
		}

		rebootTimerStatus = parseInt(result.reboot_timer.reboot_timer_status.enable, 10);
		getClockStatus = parseInt(result.reboot_timer.clock_success.enable, 10);

		if (0 == getClockStatus && 1 == rebootTimerStatus){
			$('#clock_fail_note').removeClass('hidden');
		}
		else {
			$('#clock_fail_note').addClass('hidden');
		}

		if (0 == rebootTimerStatus){
			$('#reboot_switch').val('off').slider('refresh');
			$("#time_switch_div").addClass("hidden");
		}
		else {
			$('#reboot_switch').val('on').slider('refresh');
			$("#time_switch_div").removeClass("hidden");
		}

		/* 初始化规则列表 */
		rebootRuleList = result.reboot_timer.reboot_timer_rule;
		initRebootRuleList(rebootRuleList);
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
			'reboot_timer':{
				'name':'clock_success'
			}
		};

		callAjax(data, function(result){
			getClockStatus = parseInt(result.reboot_timer.clock_success.enable, 10);

			if (0 == getClockStatus && 1 == rebootTimerStatus){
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
		if (rebootRuleArray.length >= MAX_NUM)
		{
			$('#time_switch_div a').attr("disabled", true);
		}
		else
		{
			$('#time_switch_div a').attr("disabled", false);
		}
	}

	/* 页面中添加规则条目至规则列表中 */
	function appendRebootRule(rule) {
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

		var time = decodeURIComponent(rule.reboot_time) + l('time_reboot');
		var ruleDes = decodeURIComponent(rule.name);

		ruleList.list.push({
			'secName':rule.secName,
			'name':ruleDes,
			'time':time,
			'day':day
		});
		render('reboot_rule_list_template', ruleList, addNewRuleBefore);
		//$('#reboot_rule_list').render('reboot_rule_list_template', ruleList).trigger('create');
	}

	function addNewRuleBefore(htmlContent)
	{
		$('#reboot_rule_list').prepend(htmlContent);
	}

	function initRebootRuleList(ruleList) {
		$('#reboot_rule_list').empty();

		for (var i = 0; i < ruleList.length; i++) {
			for (var key in ruleList[i]) {
				var rule = ruleList[i][key];
				rule.secName = key; /* 获取规则属性名 */
				rebootRuleArray.push(rule); /* 重新将规则组成一个数组，存储的是在转码之后的值 */
				ruleNameIdArray.push(getIdFromName(rule.secName)); /* 获取规则序号：1、2、3、4 */
				appendRebootRule(rule);
			}
		}
	}

	/* 初始化添加规则页面 */
	function restorePageSchedule() {
		gRuleName = '';
		$('#reboot_time_input').val('');
		$('#reboot_time_des').val('');
		$('input[name="reboot_time_day_select"]').prop('checked', true).checkboxradio().checkboxradio('refresh');
		showDaySelect();
	}

	/* 添加规则 */
	function addRule(rule) {
		var id = findValidNameId();
		var name = 'reboot_timer_rule_' + id;
		rule.secName = name;

		var data = {
			'method':'add',
			'reboot_timer':{
				'name':rule.secName,
				'table':'reboot_timer_rule',
				'para':{
					'name':rule.name,
					'mon':rule.mon,
					'tue':rule.tue,
					'wed':rule.wed,
					'thu':rule.thu,
					'fri':rule.fri,
					'sat':rule.sat,
					'sun':rule.sun,
					'reboot_time':rule.reboot_time
				}
			}
		};

		callAjax(data, function(result) {
			if (result.error_code !== 0) {
				dialog({'content':l('error' + result.error_code), 'close':true}, null);
				return;
			}

			rebootRuleArray.push(rule);
			ruleNameIdArray.push(id);
			appendRebootRule(rule);
			numOverLimit();
			//dialog({'content':l('add_success'), 'close':true}, null);
		});
	}

	function modifyRule(rule) {
		var index = 0;
		if ((index = ruleIndexOf(rule, rebootRuleArray)) !== -1) {
			var data = {'method':'set', 'reboot_timer':{}};
			data.reboot_timer[rule.secName] = {
				'name':rule.name,
				'mon':rule.mon,
				'tue':rule.tue,
				'wed':rule.wed,
				'thu':rule.thu,
				'fri':rule.fri,
				'sat':rule.sat,
				'sun':rule.sun,
				'reboot_time':rule.reboot_time
			};

			callAjax(data, function(result) {
				if (result.error_code !== 0) {
					dialog({'content':l('error' + result.error_code), 'close':true}, null);
					return;
				}

				rebootRuleArray[index].name = rule.name;
				rebootRuleArray[index].reboot_time = rule.reboot_time;
				rebootRuleArray[index].mon = rule.mon;
				rebootRuleArray[index].tue = rule.tue;
				rebootRuleArray[index].wed = rule.wed;
				rebootRuleArray[index].thu = rule.thu;
				rebootRuleArray[index].fri = rule.fri;
				rebootRuleArray[index].sat = rule.sat;
				rebootRuleArray[index].sun = rule.sun;

				refreshRuleListItem(rule);
			});
		}
	}

	function delRule(rule) {
		var index = 0;

		if ((index = ruleIndexOf(rule, rebootRuleArray)) !== -1) {
			var data = {
				'method':'delete',
				'reboot_timer':{
					'name':rule.secName
				}
			};

			callAjax(data, function(result) {
				if (result.error_code !== 0) {
					dialog({'content':l('error' + result.error_code), 'close':true}, null);
					return;
				}

				rebootRuleArray.splice(index, 1);
				numOverLimit();

				var id = getIdFromName(rule.secName);
				if ((index = idIndexOf(id, ruleNameIdArray)) !== -1) {
					ruleNameIdArray.splice(index, 1);
				}

				if (0 == rebootRuleArray.length) {
					data = {'method':'set', 'reboot_timer':{'reboot_timer_status':{'enable':0}}};

					callAjax(data, function(result) {
						if (result.error_code !== 0) {
							return;
						}

						$('#reboot_switch').val('off').slider('refresh');
						$("#time_switch_div").addClass("hidden");
						$('#clock_fail_note').addClass('hidden');
						rebootTimerStatus = 0;
					});
				}

				dialog({'content':l('delete_success'), 'close':true}, null);
			});
		}
	}

	/* 规则条目点击函数 */
	function rebootRuleListItemClick(obj) {
		var rule = findRuleByName(obj.children('b').text());
		if (rule === null) {
			return;
		}

		//标志编辑的是哪条规则
		gRuleName = rule.secName;

		//初始化规则编辑页面
		$('#reboot_time_des').val(decodeURIComponent(rule.name));
		$('#reboot_time_input').val(decodeURIComponent(rule.reboot_time));

		var val = false;
		var weekArr = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'];

		for (var i = 0; i < weekArr.length; i++) {
			if (rule[weekArr[i]] === '1') {
				val = true;
			}
			else {
				val = false;
			}

			var str = '#reboot_time_' + weekArr[i];
			$(str).prop('checked', val).checkboxradio().checkboxradio('refresh');
		}

		showDaySelect();
		$.mobile.changePage('#reboot_page_schedule');
	}

	function refreshRuleListItem(rule) {
		$('#reboot_rule_list').children('li').each(function() {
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

				var time = decodeURIComponent(rule.reboot_time) + l('time_reboot');
				var des = decodeURIComponent(rule.name);

				$(this).children('div').children('span').eq(0).text(time);
				$(this).children('div').children('span').eq(1).text(des);
				$(this).children('div').children('span').eq(2).text(day);
			}
		});
	}

	function rebootScheduleSave() {
		var rebootTime = $('#reboot_time_input').val();
		var rebootDes = $('#reboot_time_des').val();

		if (rebootDes === '')
		{
			dialog({
				content:l('schedule_name_empty'),
				close:true,
			}, null);
			return;
		}

		//检查开始时间是否为空
		if (rebootTime === '') {
			dialog({
				content:l('reboot_schedule_time_empty_tip'),
				close:true,
			}, null);
			return;
		}

		//检查时间格式是否合法
		if ((!rebootTimeValid(rebootTime))) {
			dialog({
				content:l('reboot_time_invalid_tip'),
				close:true,
			}, null);
			return;
		}

		var rebootRule = {};
		rebootRule.reboot_time = encodeURIComponent(rebootTime);

		rebootRule.mon = '0';
		rebootRule.tue = '0';
		rebootRule.wed = '0';
		rebootRule.thu = '0';
		rebootRule.fri = '0';
		rebootRule.sat = '0';
		rebootRule.sun = '0';

		$('input[name="reboot_time_day_select"]:checked').each(function () {
			switch ($(this).attr('id')) {
				case 'reboot_time_mon':
					rebootRule.mon = '1';
					break;

				case 'reboot_time_tue':
					rebootRule.tue = '1';
					break;

				case 'reboot_time_wed':
					rebootRule.wed = '1';
					break;

				case 'reboot_time_thu':
					rebootRule.thu = '1';
					break;

				case 'reboot_time_fri':
					rebootRule.fri = '1';
					break;

				case 'reboot_time_sat':
					rebootRule.sat = '1';
					break;

				case 'reboot_time_sun':
					rebootRule.sun = '1';
					break;
			}
		});

		//检查重复周期是否为空
		if ((rebootRule.mon === '0')
			&& (rebootRule.tue === '0')
			&& (rebootRule.wed === '0')
			&& (rebootRule.thu === '0')
			&& (rebootRule.fri === '0')
			&& (rebootRule.sat === '0')
			&& (rebootRule.sun === '0')) {
			dialog({
				content:l('reboot_schedule_day_empty_tip'),
				close:true,
			}, null);
			return;
		}

		/* 比较是否存在相同规则：描述字段（name）不参与比较 */
		for (var i = 0;i < rebootRuleArray.length; i++)
		{
			var sameRule = true;

			for (var key in rebootRule)
			{
				if (rebootRule[key] != rebootRuleArray[i][key])
				{
					sameRule = false;
					break;
				}
			}

			/* 存在相同规则 */
			if (true == sameRule)
			{
				/* 编辑规则条目和自身比较 */
				if (gRuleName === rebootRuleArray[i].secName) {
					/* 比较描述字段：若描述字段相同，则规则没有修改 */
					if (rebootDes == rebootRuleArray[i]["name"]) {
						$.mobile.changePage('#reboot_page_main');
						return;
					}
				}
				else /* 编辑规则条目和其他条目比较 */
				{
					dialog({
						content:l('reboot_schedule_is_exist'),
						close:true,
					}, null);
					return;
				}
			}
		}

		rebootRule.name = encodeURIComponent(rebootDes);

		//根据gRuleName来判断当前是新增规则还是修改现有规则
		if (gRuleName === '') {
			//添加一条新的规则
			addRule(rebootRule);
		}
		else {
			//修改一条现有规则
			rebootRule.secName = gRuleName;
			modifyRule(rebootRule);
		}

		$.mobile.changePage('#reboot_page_main');
	}

	function rebootRuleListItemDelClick(obj) {
		var delTip = l('reboot_rule_del_confirm_tip');

		if (1 == rebootRuleArray.length)
		{
			delTip = l('reboot_rule_del_all_tip');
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

		$('input[name="reboot_time_day_select"]:checked').each(function () {
			switch ($(this).attr('id')) {
				case 'reboot_time_mon':
					text += l('week_mon') + ' ';
					break;

				case 'reboot_time_tue':
					text += l('week_tue') + ' ';
					break;

				case 'reboot_time_wed':
					text += l('week_wed') + ' ';
					break;

				case 'reboot_time_thu':
					text += l('week_thu') + ' ';
					break;

				case 'reboot_time_fri':
					text += l('week_fri') + ' ';
					break;

				case 'reboot_time_sat':
					text += l('week_sat') + ' ';
					break;

				case 'reboot_time_sun':
					text += l('week_sun') + ' ';
					break;
			}
		});

		$('#reboot_day_select_tip').text(text);
	}

	/* 时间格式：xx:xx(00:00~23:59) */
	function rebootTimeValid(val) {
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

	/* 根据secName获取相应的规则条目 */
	function findRuleByName(name) {
		for (var i = 0; i < rebootRuleArray.length; i++) {
			if (rebootRuleArray[i].secName === name) {
				return rebootRuleArray[i];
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
		$('#reboot_page_main_save').click(function(){
			if ("on" == $("#reboot_switch").val() && 0 == rebootRuleArray.length){
				dialog({
					content:l('can_not_save_no_rule'),
					close:true,
				}, null);
				return;
			}

			var data = {};
			var rebootTmSta = 0;

			if ("on" == $("#reboot_switch").val())
			{
				rebootTmSta = 1;
			}

			if (rebootTimerStatus == rebootTmSta)
			{
				return;
			}

			data = {'method':'set', 'reboot_timer':{'reboot_timer_status':{'enable':rebootTmSta}}};

			callAjax(data, function(result) {
				if (result.error_code !== 0) {
					dialog({'content':l('error' + result.error_code), 'close':true}, null);
					return;
				}

				dialog({'content':l('save_success'), 'close':true}, null);
				rebootTimerStatus = rebootTmSta;
			});
		});

		$('#time_switch_div a').click(function() {
			if (rebootRuleArray.length >= MAX_NUM)
			{
				return;
			}

			restorePageSchedule();
			$.mobile.changePage('#reboot_page_schedule');
		});

		$('#reboot_page_schedule_back').click(function() {
			$.mobile.changePage('#reboot_page_main');
		});

		$('#reboot_page_schedule_save').click(rebootScheduleSave);

		$('#reboot_switch').change(function(){
			if ("off" == $("#reboot_switch").val()){
				$("#time_switch_div").addClass("hidden");
			}
			else {
				$("#time_switch_div").removeClass("hidden");
			}
		});

		$('input[name="reboot_time_day_select"]').change(showDaySelect);

		$('#reboot_rule_list').on('click', 'div', function() {
			rebootRuleListItemClick($(this));
		});

		$('#reboot_rule_list').on('click', 'img', function() {
			rebootRuleListItemDelClick($(this));
		});

		var pl = navigator.platform;
		if (pl.indexOf("iPhone") >= 0) {
			$('li input[type="time"]').each(function() {
				$(this).addClass('fix_position');
			});
		}
	});
})(jQuery);
