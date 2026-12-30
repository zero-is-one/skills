"""Physical checks, alternate fingerings and performance-order air estimates."""
from itertools import groupby, product


def route(size, repeats):
    order, marks = [], {}
    cursor = 0
    for block in repeats:
        start, end = block["start"]-1, block["end"]
        alt = block.get("second", 0)
        if not cursor <= start < end <= size or (alt and (alt != end+1 or alt > size or end-start < 2)):
            raise ValueError("Use ordered disjoint repeat blocks with consecutive single-bar endings")
        order.extend(range(cursor, end))
        order.extend(range(start, end-int(bool(alt))))
        marks.setdefault(start, {})["start"] = True
        marks.setdefault(end-1, {})["end"] = True
        if alt:
            marks[end-1]["ending"] = 1
            marks.setdefault(end, {})["ending"] = 2
        cursor = end + int(bool(alt))
        if alt:
            order.append(end)
    return order + list(range(cursor, size)), marks


def valid(keys):
    if len(set(keys)) != len(keys):
        return "duplicate button"
    if len({k.startswith("-") for k in keys}) > 1:
        return "conflicting bellows"
    if any(sum(("R" in k) == right for k in keys) > 4 for right in (False, True)):
        return "more than four buttons in one hand"
    return ""


def phrase_memory(events, layout):
    """Find earlier occurrences of 3–8 melody attacks independent of backing."""
    def pitch(k):
        return k if isinstance(k, int) else layout[k.lstrip("-")][k.startswith("-")]

    melody = [(t, tuple(sorted(pitch(k) for _,_,k,m in group if m)))
              for t,group in groupby(events, key=lambda e: e[0])]
    melody = [(t,p) for t,p in melody if p]
    previous, strength = {}, {}
    for length in range(3, 9):
        seen = {}
        for i in range(len(melody)-length+1):
            phrase = melody[i:i+length]
            signature = tuple(p for t,p in phrase)
            j = seen.setdefault(signature, i)
            if i-j < length:
                continue
            for step,(t,_) in enumerate(phrase):
                if length > strength.get(t, 0):
                    previous[t] = melody[j+step][0]
                    strength[t] = length
    return previous


def solve(events, layout, scale, bpm, lower=False):
    """Beam search over simultaneous attacks. Keep sounding fingers fixed."""

    def choices(value, lead):
        if isinstance(value, str):
            return [(value, 0)]
        return [(sign+k, 0 if n == value else 5)
                for k, pair in layout.items() if lead or "R" not in k
                for sign, n in zip(("", "-"), pair)
                if (n == value or lower and n == value-12) and (not lead or n in scale)]

    if all(isinstance(e[2], str) for e in events):
        return events
    matches = phrase_memory(events, layout)
    def requested(k):
        return k if isinstance(k, int) else layout[k.lstrip("-")][k.startswith("-")]

    # score, displacement, direction, run, previous lead, learned shapes, path
    beam = [(0, 0, None, 0, None, {}, [])]
    for t, group in groupby(events, key=lambda e: e[0]):
        group = list(group)
        if len(group) > 8:
            raise ValueError("Too many simultaneous notes")
        options = list(product(*(choices(k, m) for _, _, k, m in group)))
        options = [opt for opt in options if not valid([k for k,_ in opt])]
        new = []
        for score, pos, prev, run, last, memory, path in beam:
            held = [k for a, d, k, _ in path if a+d > t]
            for option in options:
                keys = [k for k, _ in option]
                if valid(held+keys):
                    continue
                pull = keys[0].startswith("-")
                load = sum(e[1] for e in group)*15/bpm
                delta = pos + (load if pull else -load)
                previous_end = max((x+d for x,d,_,_ in path), default=t)
                duration = max(0, t+max(e[1] for e in group)-max(t,previous_end))
                length = duration if prev != pull else run+duration
                cost = score + abs(delta)*.18 + sum(v for _, v in option)
                cost += (prev != pull)*1.5 + max(0, length-16)*.55
                notes = [(x,d,k,m) for (x,d,_,m),k in zip(group,keys)]
                lead = next((k for _,_,k,m in notes if m), last)
                if last and lead:
                    cost += .6*(("R" in last) != ("R" in lead))
                    cost += .2*abs(layout_index(layout,last)%5-layout_index(layout,lead)%5)
                # Prefer adjacent bass voices and whole-hand shapes without stretches.
                bass = [k for _,_,k,m in notes if not m]
                if bass:
                    prior = next((k for _,_,k,m in reversed(path) if not m), None)
                    def midi(k):
                        return layout[k.lstrip("-")][k.startswith("-")]
                    if prior:
                        cost += .08*min(abs(midi(prior)-midi(k)) for k in bass)
                for side in (True, False):
                    cols = [layout_index(layout,k)%5 for k in held+keys if ("R" in k)==side]
                    if len(cols)>1:
                        # Same-column buttons normally need the same finger.
                        # Outweigh motif memory, but allow deliberate substitutions.
                        cost += 12*(len(cols)-len(set(cols))) + max(0,max(cols)-min(cols)-3)
                # Compare the previous attack in each part, even across a
                # barline or intervening attacks in the other part.
                for part in (0, 1):
                    current = [k for _,_,k,m in notes if m == part]
                    if not current:
                        continue
                    previous = next((x for x,_,_,m in reversed(path) if m == part), None)
                    for x,d,old,m in reversed(path):
                        if previous is None or x < previous:
                            break
                        if m == part and x+d == t and old not in current:
                            if any(requested(k) == requested(old) for k in current):
                                cost += 8
                learned = memory.copy()
                for (_,_,value,role),k in zip(group,keys):
                    note = requested(value)
                    # The signed ID includes hand, row, button and bellows direction.
                    key = ("note",role,note)
                    preferred = memory.get(key)
                    if role and t in matches:
                        preferred = memory.get(("attack",matches[t],note),preferred)
                        cost += 5 * (preferred is not None and preferred != k)
                    if preferred is not None and preferred != k:
                        cost += 1.6 if role else .5
                    learned.setdefault(key,k)
                    if role:
                        learned["attack",t,note] = k
                new.append((cost,delta,pull,length,lead,learned,path+notes))
        if not new:
            raise ValueError(f"No playable choice at eighth {t//2}. Change register or thin the chord.")
        beam = sorted(new,key=lambda x:x[0])[:32]
    return min(beam,key=lambda x:x[0]+abs(x[1]))[-1]


def layout_index(layout, k):
    return list(layout).index(k.lstrip("-"))


def audit(events, order, width, offset, bpm, layout, budget=12):
    warnings = set()
    pos = lo = hi = total = run = longest = peak = burst = 0
    last = None
    prior_attack = {}
    elapsed = 0
    for i in order:
        for j in range(offset if i == 0 else 0, width):
            elapsed += 2
            t = 2*(i*width+j)
            keys = [k for x,d,k,_ in events if x <= t < x+d]
            if not keys:
                continue
            for part in (0, 1):
                attacks = [(k,d) for x,d,k,m in events if x == t and m == part]
                if not attacks:
                    continue
                for old,end in prior_attack.get(part, []):
                    if end == elapsed and all(k != old for k,_ in attacks) and any(
                        layout[k.lstrip("-")][k.startswith("-")] ==
                        layout[old.lstrip("-")][old.startswith("-")] for k,_ in attacks
                    ):
                        warnings.add(f"Bar entry {i+1}: review repeated pitch after {old} at eighth {j}")
                prior_attack[part] = [(k,elapsed+d) for k,d in attacks]
            reason = valid(keys)
            if reason:
                raise ValueError(f"Bar entry {i+1}, eighth {j}: {reason}")
            for right in (False, True):
                cols = [layout_index(layout,k)%5 for k in keys if ("R" in k)==right]
                for col in sorted(set(cols)):
                    if cols.count(col) < 2:
                        continue
                    shared = [k.lstrip("-") for k in keys if ("R" in k)==right
                              and layout_index(layout,k)%5 == col]
                    side = "right" if right else "left"
                    warnings.add(f"Bar entry {i+1}: possible same-finger overlap on {side} "
                                 + " + ".join(sorted(shared)))
                if len(cols)>=3 and max(cols)-min(cols)==4:
                    warnings.add(f"Check reach at bar entry {i+1}")
            pull = keys[0].startswith("-")
            if last != pull:
                run = burst = 0
            last = pull
            run += .5
            load = len(keys)*30/bpm
            burst += load
            total += load
            pos += load if pull else -load
            lo,hi = min(pos,lo),max(pos,hi)
            longest,peak = max(run,longest),max(peak,burst)
    if longest > 4:
        warnings.add("Review runs over four quarter beats")
    if peak > budget or hi-lo > budget*2 or abs(pos) > budget:
        warnings.add("Review air demand, reversals and repeat drift")
    return dict(longest_beats=longest,peak_reed_seconds=round(peak,2),
                range=[round(lo,2),round(hi,2)],net=round(pos,2),
                total=round(total,2),warnings=sorted(warnings))
