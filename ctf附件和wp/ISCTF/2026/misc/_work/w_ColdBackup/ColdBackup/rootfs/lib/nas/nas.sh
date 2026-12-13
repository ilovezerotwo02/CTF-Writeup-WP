#!/bin/sh

#账户则存储在系统账户/etc/passwd里
pwdFile="/etc/passwd"
tmpNasConfig="/tmp/nas_data"

nas_config_get(){
    echo -e $(grep "${1}" ${tmpNasConfig} | cut -d'=' -f2 | sed 's/\r//')
}

apply_samba(){
	if [ -e /etc/init.d/samba ]; then
		/etc/init.d/samba reload
	fi
}

apply_ftp(){
	if [ -e /lib/nas/vsftp.sh ]; then
		. /lib/nas/vsftp.sh
		ftp_reload > /dev/null 2>&1
	fi
}

#删除账户
del_account_proc(){
	local del_user=$1

	if [ -n "$del_user" ]; then
		local del_line="${del_user}:\*:500:500:${del_user}:\/var:\/bin\/false"
		sed -i '/^'${del_line}'/d' ${pwdFile}
		sync
		return 0
	fi

	return 0
}

#修改新账户
modify_account_proc(){
	local new_user=$1
	local old_user=$2

	#如果原账号存在则删除之
	if [ -n "$old_user" ]; then
		del_account_proc ${old_user}
	fi

	#如果还没有该新账户则创建
	local pattern="${new_user}:\*:500:500:${new_user}:\/var:\/bin\/false"
	user_count=$(cat ${pwdFile} | grep ${pattern} | wc -l)

	if [ "${user_count}" -eq "0" ]; then
		echo -e "${new_user}:*:500:500:${new_user}:/var:/bin/false" >> ${pwdFile}
		sync
	fi
}

nas_security_service(){
	local old_user
	local new_user
	local anonymous

	old_user=$(nas_config_get olduser)
	new_user=$(nas_config_get username)
	anonymous=$(nas_config_get anonymous)

	#更新账号
	if [ -n "$anonymous" ]; then
		#从加密访问改成匿名访问，要将之前的新增帐号删除
		if [ 1 = $anonymous ]; then
			del_account_proc $old_user
		fi
	fi

	#更新账号
	if [ 0 = $anonymous ]; then
		modify_account_proc $new_user $old_user
	fi

	#重启samba
	apply_samba

	#应用到ftp服务器
	apply_ftp

	return 0
}
