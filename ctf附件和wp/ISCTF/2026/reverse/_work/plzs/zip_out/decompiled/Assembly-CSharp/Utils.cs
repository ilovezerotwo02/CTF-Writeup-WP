using System;
using System.Collections.Generic;
using UnityEngine;

// Token: 0x02000004 RID: 4
public static class Utils
{
	// Token: 0x0600003D RID: 61 RVA: 0x00004F91 File Offset: 0x00003191
	public static Vector2 Add(this Vector2 origin, float angle, float distance)
	{
		return new Vector2(Mathf.Cos(angle), Mathf.Sin(angle)) * distance + origin;
	}

	// Token: 0x0600003E RID: 62 RVA: 0x00004FB0 File Offset: 0x000031B0
	public static Vector2 xy(this Vector3 v)
	{
		return new Vector2(v.x, v.y);
	}

	// Token: 0x0600003F RID: 63 RVA: 0x00004FC3 File Offset: 0x000031C3
	public static void AddMany<T>(this List<T> list, params T[] values)
	{
		list.AddRange(values);
	}

	// Token: 0x06000040 RID: 64 RVA: 0x00004FCC File Offset: 0x000031CC
	public static void Add<T>(this List<T> list, params T[] items)
	{
		list.AddRange(items);
	}
}
