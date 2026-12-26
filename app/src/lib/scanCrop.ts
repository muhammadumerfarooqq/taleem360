// Which part of the camera picture is inside the scan box? Pure maths, no page access, so it can be tested.

export interface Rect {
  left: number
  top: number
  width: number
  height: number
}

/** Extra space kept around the box, as a share of the box size, on each side. */
export const CROP_MARGIN = 0.04

/**
 * `video` and `frame` are the on-screen rectangles (getBoundingClientRect) of the video element and the scan box.
 * `sourceWidth` and `sourceHeight` are the real size of the camera picture (videoWidth, videoHeight).
 * The video must be shown with `object-fit: cover` and centred (see .scan-video): it is scaled evenly until it
 * fills its element, and what sticks out is cut off equally on both sides.
 *
 * Returns the part to save in whole camera pixels, always inside the picture, or null if it cannot be worked out.
 */
export function scanCrop(video: Rect, frame: Rect, sourceWidth: number, sourceHeight: number, margin = CROP_MARGIN): Rect | null {
  const numbers = [video.left, video.top, video.width, video.height, frame.left, frame.top, frame.width, frame.height, sourceWidth, sourceHeight, margin]
  if (!numbers.every(Number.isFinite)) return null
  if (Math.min(video.width, video.height, frame.width, frame.height, sourceWidth, sourceHeight) <= 0) return null

  // Screen pixels per camera pixel, and where the (partly hidden) picture starts on the screen.
  const scale = Math.max(video.width / sourceWidth, video.height / sourceHeight)
  const pictureLeft = video.left + (video.width - sourceWidth * scale) / 2
  const pictureTop = video.top + (video.height - sourceHeight * scale) / 2

  const clamp = (value: number, max: number) => Math.min(max, Math.max(0, Math.round(value)))
  const left = clamp((frame.left - frame.width * margin - pictureLeft) / scale, sourceWidth)
  const right = clamp((frame.left + frame.width * (1 + margin) - pictureLeft) / scale, sourceWidth)
  const top = clamp((frame.top - frame.height * margin - pictureTop) / scale, sourceHeight)
  const bottom = clamp((frame.top + frame.height * (1 + margin) - pictureTop) / scale, sourceHeight)

  // The box does not lie over the picture at all.
  if (right <= left || bottom <= top) return null
  return { left, top, width: right - left, height: bottom - top }
}
