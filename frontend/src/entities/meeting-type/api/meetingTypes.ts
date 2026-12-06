import { queryOptions, useMutation, useQueryClient } from "@tanstack/react-query";
import { createMeetingType, listMeetingTypes, type NewMeetingType } from "@/shared/api";

export const meetingTypesQuery = queryOptions({
  queryKey: ["meeting-types"],
  queryFn: async ({ signal }) => (await listMeetingTypes({ signal, throwOnError: true })).data,
});

export function useCreateMeetingType() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: async (body: NewMeetingType) =>
      (await createMeetingType({ body, throwOnError: true })).data,
    onSuccess: () => client.invalidateQueries({ queryKey: meetingTypesQuery.queryKey }),
  });
}
