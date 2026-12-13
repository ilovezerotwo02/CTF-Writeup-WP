#!/bin/sh

PATH=$PATH:/tmp/usr/bin

MAX_MOUNT_TIMES=5
MAX_UMOUNT_TIMES=5

if [ -e /lib/nas/vsftp.sh ]; then
	. /lib/nas/vsftp.sh
fi

if [ -e /lib/nas/samba.sh ]; then
	. /lib/nas/samba.sh
fi

usage() {
        local basename=$1
        echo "usage: $basename <type> [<args>]"
        echo
        echo "Supported commands are:"
        echo "  cifs       for Windows sharing and samba of Linux."
        echo "             e.g. $basename cifs 192.168.1.100 share /mnt/cifs username password"
        echo "  nfs        for Sun RPC based NFS protocol."
        echo "             e.g. $basename nfs 192.168.1.100 /home/admin/share/nfs /mnt/nfs"
        echo
}

mount_cifs() {
	local input_addr=$1;shift;
	local input_path=$1;shift;
	local mnt_dir=$1;shift;
	local username=$1;shift;
	local passwd=$1;shift;

	local fixed_opt="nounix,noserverino,dir_mode=0777,file_mode=0777,iocharset=utf8"

	if [ -z "$username" ]; then
		echo "Username cannot be empty."
		exit -1
	fi

	# Expected mount cmd:
	#   mount -t cifs //192.168.1.100/share /mnt/cifs01 -o username=usr,
	#            password=passwd,path=\\\\192.168.1.100\\share...

	# User input is supposed to start with IP or domain name, but
	# different user might follow different format style with slash(Unix) or backslash(Windows)

	# url: 192.168.1.100 input_path: share/cifs -> //192.168.1.100/share/cifs
	local url="//"$input_addr$input_path

	# Format remote url with slash
	#   url: //192.168.1.100/share\cifs -> //192.168.1.100/share/cifs
	url=$(echo $url | sed 's/\\/\//g')

	# Convert a copy of backslash for Windows compatibility
	#   url: //192.168.1.100/share -> \\\\192.168.1.100\\share
	# @path is for mount option 'path'; terminal need double-backslash for converting but shell does not
	local path=$(echo $url | sed 's/\//\\/g')

	#local mount_cmd="mount -t cifs "$url" "$mnt_dir" -o username="$username",password="$passwd",path="$path","$fixed_opt
	#echo "$mount_cmd"

	lock "/var/run/mount_nas_lock"

	#初始化为非0，mount命令执行成功时，返回值为0
	local result=255
	local count=0
	local mnt_target_exist=$(mount | grep "$mnt_dir")

	#挂载条目已经存在
	if [ ! -z "$mnt_target_exist" ]; then
		echo "$mnt_dir has been mounted, found $mnt_target_exist in /proc/mounts"
		lock -u "/var/run/mount_nas_lock"
		return 0
	fi

	#在挂载之前，需要有挂载点，没有就创建。原来的代码放在33行,现移动到锁内
	if [ ! -d $mnt_dir ]; then
		mkdir -p $mnt_dir
	fi

	while [[ -z "$mnt_target_exist" && "$result" != "0" && $count -lt $MAX_MOUNT_TIMES ]]
	do
		if [ -n "$passwd" ]; then
			mount -t cifs $url $mnt_dir -o username=$username,password=$passwd,path=$path,$fixed_opt
		else
			mount -t cifs $url $mnt_dir -o username=$username,path=$path,$fixed_opt
		fi
		result=$?

		if [[ "$result" != "0" ]]; then
			sleep 5 #第2次以上尝试mount，每次间隔5秒
			let "count=$count+1"
			mnt_target_exist=$(mount | grep "$mnt_dir")
			echo "[NAS] mount failed! try again! try times=$count"
		fi
	done

	[ "$result" != "0" ] && {

		local fileCount=`ls ${mnt_dir} | wc -l`

		# 保证没有设备挂载，且文件夹为空，才删除掉文件夹
		if [[ -z "$mnt_target_exist" && "$fileCount" -eq "0" ]]; then
			rm -rf $mnt_dir
		fi

		lock -u "/var/run/mount_nas_lock"

		return $result
	}

	lock -u "/var/run/mount_nas_lock"

	if [ -e /tmp/nas_data ]; then
		if [ -e /lib/nas/vsftp.sh ]; then
			ftp_reload
		fi

		if [ -e /lib/nas/samba.sh ]; then
			samba_restart
		fi
	fi

	return $result
}

umount_cifs()
{
	local mnt_dir=$1
	local mac=$2
	local result=255
	local count=0

	if [ -e /lib/nas/samba.sh ]; then
		samba_stop
	fi

	if [ -e /lib/nas/vsftp.sh ]; then
		ftp_stop
	fi

	lock "/var/run/mount_nas_lock"

	local mnt_target_exist=$(mount | grep "$mnt_dir")

	while [[ ! -z "$mnt_target_exist" && "$result" != "0" && $count -lt $MAX_UMOUNT_TIMES ]]
	do
		umount -f -l $mnt_dir
		result=$?

		if [ "$result" != "0" ]; then
			sleep 5 #第2次以上尝试umount，每次间隔5秒
			let "count=$count+1"
			mnt_target_exist=$(mount | grep "$mnt_dir")
			echo "[NAS] umount failed! try again! try times=$count"
		fi
	done

	[ "$result" != "0" ] && {
		lock -u "/var/run/mount_nas_lock"
		nas --umount_finish $mac
		return $result
	}

	if [[ -d $mnt_dir ]]; then
		# 保证卸载成功后，才删除掉
		if [[ -z "$mnt_target_exist" ]]; then
			rm -rf $mnt_dir
		fi
	fi

	lock -u "/var/run/mount_nas_lock"

	if [ -e /tmp/nas_data ]; then
		if [ -e /lib/nas/vsftp.sh ]; then
			ftp_reload
		fi

		if [ -e /lib/nas/samba.sh ]; then
			samba_restart
		fi
	fi

	nas --umount_finish $mac
	return $result
}

#该函数TDMP-BCM项目暂时没有用到，如果使用，可能需要修改适配
mount_nfs() {
	local fixed_opt="nolock,soft,timeo=10,retrans=3,actimeo=5"
	local ip=$1;shift;
	local path=$1;shift;
	local mnt_dir=$1;shift;

	if [ -z "$path" ]; then
		echo "NFS path cannot be empty."
		exit -1
	fi

	if [ ! -d $mnt_dir ]; then
		mkdir -p $mnt_dir
	fi

	#local mount_cmd="mount -t nfs "$ip":"$path" "$mnt_dir" -o "$fixed_opt
	#echo "$mount_cmd"
	mount -t nfs $ip:$path $mnt_dir -o $fixed_opt
}